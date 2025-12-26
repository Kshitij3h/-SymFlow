"""
SymFlow Language Action Model (LAM)

Hybrid neuro-symbolic validation system combining:
- Rule Guards: Fast structural validation (< 1ms)
- Phi-3 Mini: Intelligent semantic analysis (~2-5s)

This module consolidates all LAM components into a single file.
"""
import json
import subprocess
from typing import List, Dict, Any
from core.rdf_parser import Task


# ============================================================================
# RULE GUARDS - Fast Structural Validation
# ============================================================================

class RuleGuards:
    """Fast, deterministic validation guards."""
    
    def validate(self, tasks: List[Task]) -> Dict[str, Any]:
        """
        Run critical validation checks.
        
        Returns:
            Dictionary with:
            - valid: bool (False if any critical error)
            - errors: list of error messages
            - warnings: list of warning messages
        """
        errors = []
        warnings = []
        
        # Critical checks (blocking)
        for task in tasks:
            # Must have agent
            if not task.agent:
                errors.append({
                    'severity': 'error',
                    'task': task.name,
                    'message': 'Missing required field: agent',
                    'rule': 'required_fields'
                })
            
            # Must have name
            if not task.name:
                errors.append({
                    'severity': 'error',
                    'task': 'unknown',
                    'message': 'Task missing name',
                    'rule': 'required_fields'
                })
        
        # Check dependencies exist
        task_names = {task.name for task in tasks}
        for task in tasks:
            for dep in task.dependencies:
                if dep not in task_names:
                    errors.append({
                        'severity': 'error',
                        'task': task.name,
                        'message': f'Dependency "{dep}" does not exist',
                        'rule': 'dependency_exists'
                    })
        
        # Check for at least one root task
        root_tasks = [task for task in tasks if not task.dependencies]
        if not root_tasks:
            errors.append({
                'severity': 'error',
                'task': 'workflow',
                'message': 'No root tasks found (all tasks have dependencies)',
                'rule': 'root_task_required'
            })
        
        # Non-critical warnings
        for task in tasks:
            if not task.outputs:
                warnings.append({
                    'severity': 'warning',
                    'task': task.name,
                    'message': 'Task has no outputs',
                    'rule': 'best_practice'
                })
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }


# ============================================================================
# PHI-3 LAM - Intelligent Semantic Analysis
# ============================================================================

class Phi3LAM:
    """Phi-3 Mini-based semantic analyzer."""
    
    def __init__(self, model: str = "phi3:mini"):
        """
        Initialize Phi-3 LAM.
        
        Args:
            model: Ollama model name (default: phi3:mini)
        """
        self.model = model
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is available."""
        try:
            # Check if ollama command exists
            result = subprocess.run(
                ['ollama', 'list'],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise RuntimeError("Ollama not running")
            
            # Use ollama via subprocess (no Python package needed)
            self.use_subprocess = True
            
        except (FileNotFoundError, subprocess.TimeoutExpired, RuntimeError) as e:
            raise ImportError(
                f"Ollama not available: {e}. "
                "Make sure Ollama is installed and running."
            )
    
    def analyze(self, tasks: List[Task], guard_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform deep semantic analysis using Phi-3.
        
        Args:
            tasks: List of workflow tasks
            guard_results: Results from rule guards
            
        Returns:
            Dictionary with issues, suggestions, confidence, explanation
        """
        # Format workflow for Phi-3
        workflow_desc = self._format_workflow(tasks)
        
        # Create validation prompt
        prompt = self._create_prompt(workflow_desc, guard_results)
        
        try:
            # Call ollama via subprocess
            result = subprocess.run(
                ['ollama', 'run', self.model, '--format', 'json'],
                input=prompt.encode(),
                capture_output=True,
                timeout=30
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Ollama failed: {result.stderr.decode()}")
            
            # Parse response
            response_text = result.stdout.decode().strip()
            result_data = json.loads(response_text)
            return self._validate_response(result_data)
            
        except Exception as e:
            # Fallback if Phi-3 fails
            return {
                'issues': [],
                'suggestions': [],
                'confidence': 80,
                'explanation': f'Phi-3 analysis unavailable: {str(e)}',
                'error': str(e)
            }
    
    def _format_workflow(self, tasks: List[Task]) -> str:
        """Convert tasks to human-readable description."""
        lines = ["WORKFLOW STRUCTURE:"]
        lines.append("")
        
        for i, task in enumerate(tasks, 1):
            lines.append(f"{i}. Task: {task.name}")
            lines.append(f"   Agent: {task.agent}")
            lines.append(f"   Convention: {task.agent_convention}")
            
            if task.dependencies:
                lines.append(f"   Depends on: {', '.join(task.dependencies)}")
            else:
                lines.append(f"   Depends on: (none - root task)")
            
            if task.inputs:
                lines.append(f"   Inputs: {', '.join(task.inputs)}")
            else:
                lines.append(f"   Inputs: (none)")
            
            if task.outputs:
                lines.append(f"   Outputs: {', '.join(task.outputs)}")
            else:
                lines.append(f"   Outputs: (none)")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _create_prompt(self, workflow_desc: str, guard_results: Dict[str, Any]) -> str:
        """Create validation prompt for Phi-3."""
        prompt = f"""You are an expert workflow validation system. Analyze this RDF workflow for semantic issues and optimization opportunities.

{workflow_desc}

RULE GUARD RESULTS:
- Structural errors: {len(guard_results['errors'])}
- Warnings: {len(guard_results['warnings'])}

YOUR TASK:
Perform deep semantic analysis focusing on:
1. Data flow consistency (do inputs match dependency outputs?)
2. Naming conventions and clarity
3. Parallelization opportunities
4. Best practices for workflow design
5. Potential runtime issues

Provide your analysis as JSON with this EXACT structure:
{{
  "issues": [
    {{"severity": "warning", "task": "TaskName", "message": "Issue description", "suggestion": "How to fix"}}
  ],
  "suggestions": [
    {{"type": "optimization|best_practice|refactoring", "message": "Suggestion description", "benefit": "Expected benefit"}}
  ],
  "confidence": 85,
  "explanation": "Brief summary of workflow quality and main findings"
}}

IMPORTANT:
- Only include REAL issues, not hypothetical ones
- Be specific about which tasks have problems
- Confidence should be 0-100 (higher = better workflow)
- Keep explanation under 2 sentences
- If workflow is good, say so clearly
"""
        return prompt
    
    def _validate_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize Phi-3 response."""
        # Ensure required fields exist
        normalized = {
            'issues': result.get('issues', []),
            'suggestions': result.get('suggestions', []),
            'confidence': result.get('confidence', 80),
            'explanation': result.get('explanation', 'Analysis complete')
        }
        
        # Validate confidence range
        normalized['confidence'] = max(0, min(100, normalized['confidence']))
        
        return normalized


# ============================================================================
# HYBRID LAM - Orchestrator
# ============================================================================

class HybridLAM:
    """
    Hybrid Language Action Model.
    
    Combines deterministic rule guards with Phi-3 intelligence
    for comprehensive workflow validation.
    """
    
    def __init__(self, use_phi3: bool = True, model: str = "phi3:mini"):
        """
        Initialize hybrid LAM.
        
        Args:
            use_phi3: Enable Phi-3 analysis (disable for fast mode)
            model: Phi-3 model name
        """
        self.guards = RuleGuards()
        self.use_phi3 = use_phi3
        
        if use_phi3:
            try:
                self.phi3 = Phi3LAM(model=model)
            except ImportError as e:
                print(f"   ⚠ Phi-3 unavailable: {e}")
                print(f"   ℹ Falling back to rule guards only")
                self.use_phi3 = False
    
    def analyze(self, tasks: List[Task]) -> Dict[str, Any]:
        """
        Analyze workflow with hybrid approach.
        
        Args:
            tasks: List of workflow tasks
            
        Returns:
            Dictionary with validation results
        """
        # Stage 1: Rule Guards (always runs)
        guard_results = self.guards.validate(tasks)
        
        if not guard_results['valid']:
            # Critical errors - stop immediately
            return {
                'valid': False,
                'confidence': 0.0,
                'issues': guard_results['errors'],
                'suggestions': [],
                'metadata': self._collect_metadata(tasks),
                'source': 'rule_guards',
                'explanation': 'Critical structural errors found'
            }
        
        # Stage 2: Phi-3 Analysis (optional)
        if self.use_phi3:
            try:
                phi3_results = self.phi3.analyze(tasks, guard_results)
                
                # Combine results
                all_issues = guard_results['warnings'] + phi3_results['issues']
                
                return {
                    'valid': True,
                    'confidence': phi3_results['confidence'] / 100.0,
                    'issues': all_issues,
                    'suggestions': phi3_results['suggestions'],
                    'metadata': self._collect_metadata(tasks),
                    'source': 'phi3_lam',
                    'explanation': phi3_results['explanation']
                }
            
            except Exception as e:
                print(f"   ⚠ Phi-3 analysis failed: {e}")
                print(f"   ℹ Using rule guards only")
                # Fall through to rule-only results
        
        # Fallback: Rule guards only
        confidence = 1.0 if not guard_results['warnings'] else 0.9
        
        return {
            'valid': True,
            'confidence': confidence,
            'issues': guard_results['warnings'],
            'suggestions': self._generate_basic_suggestions(tasks),
            'metadata': self._collect_metadata(tasks),
            'source': 'rule_guards',
            'explanation': 'Passed structural validation'
        }
    
    def _generate_basic_suggestions(self, tasks: List[Task]) -> List[Dict[str, Any]]:
        """Generate basic suggestions without Phi-3."""
        suggestions = []
        
        # Suggest parallelization
        independent_tasks = [task for task in tasks if not task.dependencies]
        if len(independent_tasks) > 1:
            task_names = [t.name for t in independent_tasks]
            suggestions.append({
                'type': 'optimization',
                'message': f'Tasks {", ".join(task_names)} can run in parallel',
                'benefit': 'Reduced execution time'
            })
        
        return suggestions
    
    def _collect_metadata(self, tasks: List[Task]) -> Dict[str, Any]:
        """Collect workflow metadata."""
        root_tasks = [t for t in tasks if not t.dependencies]
        
        return {
            'total_tasks': len(tasks),
            'root_tasks': len(root_tasks),
            'max_depth': self._calculate_max_depth(tasks)
        }
    
    def _calculate_max_depth(self, tasks: List[Task]) -> int:
        """Calculate maximum depth of dependency graph."""
        task_map = {task.name: task for task in tasks}
        memo = {}
        
        def depth(task_name: str) -> int:
            if task_name in memo:
                return memo[task_name]
            
            task = task_map.get(task_name)
            if not task or not task.dependencies:
                memo[task_name] = 1
                return 1
            
            max_dep_depth = max(depth(dep) for dep in task.dependencies)
            memo[task_name] = max_dep_depth + 1
            return memo[task_name]
        
        if not tasks:
            return 0
        
        return max(depth(task.name) for task in tasks)
