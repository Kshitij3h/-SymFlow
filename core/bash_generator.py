"""
Bash Script Generator for SymFlow

Generates ACID-compliant bash execution scripts from workflow DAGs.
"""
from typing import List, Dict
from pathlib import Path
from core.rdf_parser import Task


class BashGenerator:
    """Generates ACID-safe bash scripts for workflow execution."""
    
    def __init__(self):
        self.script_lines = []
        
    def generate_script(self, tasks: List[Task], execution_order: List[str]) -> str:
        """
        Generate a complete bash script for workflow execution.
        
        Args:
            tasks: List of all tasks
            execution_order: Topologically sorted task names
            
        Returns:
            Complete bash script as string
        """
        # Create task lookup
        task_map = {task.name: task for task in tasks}
        
        # Initialize script
        self.script_lines = []
        self._add_header()
        
        # Generate execution blocks for each task
        for task_name in execution_order:
            task = task_map[task_name]
            self._add_task_block(task)
        
        # Add footer
        self._add_footer()
        
        return "\n".join(self.script_lines)
    
    def _add_header(self):
        """Add bash script header with error handling."""
        self.script_lines.extend([
            "#!/bin/bash",
            "#",
            "# SymFlow Generated Pipeline",
            "# Auto-generated workflow execution script",
            "#",
            "",
            "set -e  # Exit immediately on error",
            "set -u  # Exit on undefined variable",
            "set -o pipefail  # Catch errors in pipes",
            "",
            "echo '════════════════════════════════════════════════════════════════'",
            "echo '  SymFlow Pipeline Execution'",
            "echo '════════════════════════════════════════════════════════════════'",
            "echo ''",
            ""
        ])
    
    def _add_task_block(self, task: Task):
        """Generate ACID-safe execution block for a single task."""
        self.script_lines.extend([
            f"# ─────────────────────────────────────────────────────────────────",
            f"# Task: {task.name}",
            f"# ─────────────────────────────────────────────────────────────────",
            f"echo '▶ Running task: {task.name}'",
            f"echo '  Agent: {task.agent}'",
        ])
        
        # Show inputs
        if task.inputs:
            self.script_lines.append(f"echo '  Inputs: {', '.join(task.inputs)}'")
        
        # Show outputs
        if task.outputs:
            self.script_lines.append(f"echo '  Outputs: {', '.join(task.outputs)}'")
        
        self.script_lines.append("")
        
        # Create output directories
        for output in task.outputs:
            output_dir = str(Path(output).parent)
            if output_dir and output_dir != '.':
                self.script_lines.append(f"mkdir -p {output_dir}")
        
        if task.outputs:
            self.script_lines.append("")
        
        # Generate ACID-compliant execution
        if task.outputs:
            self._add_acid_execution(task)
        else:
            self._add_simple_execution(task)
        
        self.script_lines.extend([
            f"echo '✓ Task {task.name} completed successfully'",
            "echo ''",
            ""
        ])
    
    def _add_acid_execution(self, task: Task):
        """Add ACID-compliant execution with temporary files."""
        # Declare temp file variables
        for i, output in enumerate(task.outputs):
            self.script_lines.append(f'TMP_OUT_{i}="{output}.tmp"')
        
        self.script_lines.append("")
        
        # Build command based on agent convention
        cmd_parts = [task.agent]
        cmd_parts.extend(task.inputs)
        
        convention = task.agent_convention
        
        if convention == "args":
            # Pass outputs as command-line arguments
            cmd_parts.extend([f'"$TMP_OUT_{i}"' for i in range(len(task.outputs))])
            cmd = " ".join(cmd_parts)
            
        elif convention == "stdout":
            # Redirect stdout/stderr to temp files
            if len(task.outputs) == 1:
                cmd = " ".join(cmd_parts) + ' > "$TMP_OUT_0"'
            elif len(task.outputs) == 2:
                cmd = " ".join(cmd_parts) + ' > "$TMP_OUT_0" 2> "$TMP_OUT_1"'
            else:
                # Multiple outputs: agent must handle file creation
                cmd = " ".join(cmd_parts)
                
        elif convention == "hybrid":
            # Pass outputs as args, but also redirect stdout to last output
            if len(task.outputs) >= 2:
                # Pass all but last output as args
                cmd_parts.extend([f'"$TMP_OUT_{i}"' for i in range(len(task.outputs) - 1)])
                # Redirect stdout to last output
                cmd = " ".join(cmd_parts) + f' > "$TMP_OUT_{len(task.outputs) - 1}"'
            else:
                # Single output: just redirect
                cmd = " ".join(cmd_parts) + ' > "$TMP_OUT_0"'
        
        else:
            raise ValueError(f"Unknown agent convention: {convention}")
        
        # Execute with error handling
        self.script_lines.extend([
            f"if {cmd}; then",
            "    # Success: atomically move temp files to final locations"
        ])
        
        for i, output in enumerate(task.outputs):
            self.script_lines.extend([
                f'    if [ -f "$TMP_OUT_{i}" ]; then',
                f'        mv "$TMP_OUT_{i}" "{output}"',
                f'        echo "  ✓ Created: {output}"',
                f'    fi'
            ])
        
        self.script_lines.extend([
            "else",
            f"    # Failure: cleanup temp files and exit",
            f"    echo '✗ Task {task.name} failed' >&2"
        ])
        
        for i in range(len(task.outputs)):
            self.script_lines.append(f'    rm -f "$TMP_OUT_{i}"')
        
        self.script_lines.extend([
            "    exit 1",
            "fi",
            ""
        ])
    
    def _add_simple_execution(self, task: Task):
        """Add simple execution for tasks without outputs."""
        cmd_parts = [task.agent]
        cmd_parts.extend(task.inputs)
        cmd = " ".join(cmd_parts)
        
        self.script_lines.extend([
            f"if ! {cmd}; then",
            f"    echo '✗ Task {task.name} failed' >&2",
            "    exit 1",
            "fi",
            ""
        ])
    
    def _add_footer(self):
        """Add script footer."""
        self.script_lines.extend([
            "echo '════════════════════════════════════════════════════════════════'",
            "echo '  ✓ Pipeline completed successfully!'",
            "echo '════════════════════════════════════════════════════════════════'",
            ""
        ])
    
    def validate_syntax(self, script: str) -> bool:
        """
        Validate bash script syntax.
        
        Args:
            script: Bash script content
            
        Returns:
            True if syntax is valid
        """
        import subprocess
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False) as f:
            f.write(script)
            temp_path = f.name
        
        try:
            result = subprocess.run(
                ['bash', '-n', temp_path],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        finally:
            Path(temp_path).unlink()


def main():
    """Test the bash generator."""
    from core.rdf_parser import RDFParser
    from core.dag import DAG
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python bash_generator.py <workflow.ttl> [output.sh]")
        sys.exit(1)
    
    # Parse workflow
    parser = RDFParser()
    tasks = parser.parse(sys.argv[1])
    
    # Build DAG
    dag = DAG()
    for task in tasks:
        dag.add_task(task)
    
    dag.validate()
    order = dag.get_execution_order()
    
    # Generate script
    generator = BashGenerator()
    script = generator.generate_script(tasks, order)
    
    # Validate syntax
    if generator.validate_syntax(script):
        print("✓ Generated script has valid bash syntax")
    else:
        print("✗ Generated script has syntax errors")
        sys.exit(1)
    
    # Write to file
    output_file = sys.argv[2] if len(sys.argv) > 2 else "generated_pipeline.sh"
    output_path = Path(output_file)
    output_path.write_text(script)
    output_path.chmod(0o755)
    
    print(f"✓ Pipeline script written to: {output_file}")
    print(f"  Run with: ./{output_file}")


if __name__ == '__main__':
    main()
