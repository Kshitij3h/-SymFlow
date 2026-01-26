#!/usr/bin/env python3
"""
SymFlow: Neuro-Symbolic Workflow Orchestration System

Main entry point for workflow orchestration.
"""
import argparse
import sys
from pathlib import Path

from core.rdf_parser import RDFParser
from core.dag import DAG, DAGError
from core.bash_generator import BashGenerator
from core.c3an_adapter import C3ANAdapter


def main():
    parser = argparse.ArgumentParser(
        description='SymFlow: Neuro-Symbolic Workflow Orchestrator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate pipeline script
  python symflow.py workflows/dummy_workflow.ttl -o pipeline.sh
  
  # Generate and visualize DAG
  python symflow.py workflows/ml_pipeline.ttl --visualize
  
  # Skip LAM validation (for testing)
  python symflow.py workflows/dummy_workflow.ttl --skip-lam
        """
    )
    
    parser.add_argument(
        'workflow',
        help='Path to RDF workflow file (.ttl) or C3AN JSON export (.json)'
    )
    parser.add_argument(
        '--output', '-o',
        default='run_pipeline.sh',
        help='Output bash script path (default: run_pipeline.sh)'
    )
    parser.add_argument(
        '--skip-lam',
        action='store_true',
        help='Skip LAM validation entirely'
    )
    parser.add_argument(
        '--fast-mode',
        action='store_true',
        help='Use fast mode (rule guards only, skip Phi-3 analysis)'
    )
    parser.add_argument(
        '--visualize', '-v',
        action='store_true',
        help='Generate and display DAG visualization'
    )
    parser.add_argument(
        '--validate-only',
        action='store_true',
        help='Only validate workflow, do not generate script'
    )
    
    args = parser.parse_args()
    
    try:
        # Phase 0: Check for C3AN JSON and convert if needed
        workflow_path = args.workflow
        if workflow_path.endswith('.json'):
            print(f"🔄 Detected C3AN JSON format: {workflow_path}")
            adapter = C3ANAdapter()
            workflow_path = adapter.convert_to_ttl(workflow_path)
            
        # Phase 1: Parse RDF workflow
        print(f"📖 Parsing RDF workflow: {workflow_path}")
        rdf_parser = RDFParser()
        tasks = rdf_parser.parse(workflow_path)
        print(f"   ✓ Found {len(tasks)} tasks")
        
        # Phase 2: LAM Analysis
        if not args.skip_lam:
            print("🧠 Running LAM analysis...")
            try:
                from core.lam import HybridLAM
                
                # Initialize hybrid LAM (with or without Phi-3)
                lam = HybridLAM(use_phi3=not args.fast_mode)
                
                if args.fast_mode:
                    print("   ⚡ Fast mode: Rule guards only")
                else:
                    print("   🤖 Full mode: Rule guards + Phi-3 semantic analysis")
                
                analysis = lam.analyze(tasks)
                
                # Show issues
                if analysis['issues']:
                    for issue in analysis['issues']:
                        # Safely access all fields (Phi-3 may return incomplete data)
                        severity = issue.get('severity', 'info')
                        severity_icon = {
                            'error': '✗',
                            'warning': '⚠',
                            'info': 'ℹ'
                        }.get(severity, '•')
                        task = issue.get('task', 'unknown')
                        msg = issue.get('message', 'No message provided')
                        if 'suggestion' in issue:
                            msg += f" → {issue['suggestion']}"
                        print(f"   {severity_icon} [{severity.upper()}] {task}: {msg}")
                
                # Show suggestions
                if analysis.get('suggestions'):
                    print("   💡 Suggestions:")
                    for suggestion in analysis['suggestions']:
                        # Safely access fields (Phi-3 may return incomplete data)
                        sug_type = suggestion.get('type', 'suggestion').upper()
                        sug_msg = suggestion.get('message', 'No message provided')
                        print(f"      {sug_type}: {sug_msg}")
                        if 'benefit' in suggestion:
                            print(f"         Benefit: {suggestion['benefit']}")
                
                # Show explanation (from Phi-3)
                if 'explanation' in analysis and analysis['source'] == 'phi3_lam':
                    print(f"   📝 {analysis['explanation']}")
                
                # Exit if invalid
                if not analysis['valid']:
                    print("\n❌ Workflow validation failed")
                    sys.exit(1)
                
                print(f"   ✓ Workflow validated (confidence: {analysis['confidence']:.0%})")
                print(f"   ℹ Analysis source: {analysis['source']}")
                
            except ImportError as e:
                print(f"   ⚠ LAM module error: {e}")
                print("   ℹ Continuing without validation")
        else:
            print("🧠 LAM analysis skipped")
        
        # Phase 3: Build DAG
        print("🔗 Building dependency graph...")
        dag = DAG()
        for task in tasks:
            dag.add_task(task)
        
        dag.validate()
        print("   ✓ DAG is valid (no cycles detected)")
        
        execution_order = dag.get_execution_order()
        print(f"   ✓ Execution order: {' → '.join(execution_order)}")
        
        # Show parallelization opportunities
        groups = dag.get_parallelizable_groups()
        if len(groups) > 1:
            print(f"   ℹ Parallelization potential: {len(groups)} levels")
        
        # Visualize if requested
        if args.visualize:
            print("\n📊 DAG Visualization:")
            print(dag.visualize())
        
        # Exit if validate-only mode
        if args.validate_only:
            print("\n✅ Workflow validation complete")
            return 0
        
        # Phase 4: Generate Bash script
        print("\n⚙️  Generating execution script...")
        generator = BashGenerator()
        script = generator.generate_script(tasks, execution_order)
        
        # Validate bash syntax
        if not generator.validate_syntax(script):
            print("❌ Generated script has syntax errors")
            sys.exit(1)
        
        print("   ✓ Bash syntax validated")
        
        # Write to file
        output_path = Path(args.output)
        output_path.write_text(script)
        output_path.chmod(0o755)  # Make executable
        
        print(f"   ✓ Script written to: {output_path}")
        print(f"\n✅ Pipeline ready!")
        print(f"   Run with: ./{output_path}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        return 1
    except ValueError as e:
        print(f"❌ Parsing error: {e}")
        return 1
    except DAGError as e:
        print(f"❌ DAG validation failed: {e}")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
