"""
DAG Builder and Validator for SymFlow

Constructs directed acyclic graphs from task dependencies and validates them.
"""
from typing import List, Dict, Set, Optional
from collections import defaultdict, deque
from core.rdf_parser import Task


class DAGError(Exception):
    """Raised when DAG validation fails."""
    pass


class DAG:
    """Directed Acyclic Graph for task dependencies."""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.graph: Dict[str, List[str]] = defaultdict(list)
        self.reverse_graph: Dict[str, List[str]] = defaultdict(list)
        
    def add_task(self, task: Task):
        """Add a task to the DAG."""
        self.tasks[task.name] = task
        
        # Build adjacency lists
        for dep in task.dependencies:
            # dep -> task (dependency points to dependent)
            self.graph[dep].append(task.name)
            self.reverse_graph[task.name].append(dep)
    
    def validate(self) -> bool:
        """
        Validate the DAG structure.
        
        Checks:
        - No cycles
        - All dependencies exist
        - At least one root node
        
        Returns:
            True if valid
            
        Raises:
            DAGError: If validation fails
        """
        # Check all dependencies exist
        for task_name, task in self.tasks.items():
            for dep in task.dependencies:
                if dep not in self.tasks:
                    raise DAGError(
                        f"Task '{task_name}' depends on non-existent task '{dep}'"
                    )
        
        # Check for cycles using DFS
        if self._has_cycle():
            raise DAGError("Workflow contains circular dependencies")
        
        # Check for at least one root node
        roots = self._get_root_nodes()
        if not roots:
            raise DAGError("Workflow has no root tasks (all tasks have dependencies)")
        
        return True
    
    def _has_cycle(self) -> bool:
        """Detect cycles using DFS with color marking."""
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {task: WHITE for task in self.tasks}
        
        def visit(node: str) -> bool:
            """DFS visit - returns True if cycle detected."""
            if color[node] == GRAY:
                return True  # Back edge = cycle
            if color[node] == BLACK:
                return False  # Already processed
            
            color[node] = GRAY
            for neighbor in self.graph.get(node, []):
                if visit(neighbor):
                    return True
            color[node] = BLACK
            return False
        
        for task in self.tasks:
            if color[task] == WHITE:
                if visit(task):
                    return True
        return False
    
    def _get_root_nodes(self) -> List[str]:
        """Get tasks with no dependencies."""
        return [
            task_name for task_name, task in self.tasks.items()
            if not task.dependencies
        ]
    
    def get_execution_order(self) -> List[str]:
        """
        Get topologically sorted execution order using Kahn's algorithm.
        
        Returns:
            List of task names in execution order
            
        Raises:
            DAGError: If DAG is invalid
        """
        # Calculate in-degrees
        in_degree = {task: len(self.tasks[task].dependencies) for task in self.tasks}
        
        # Queue of tasks with no dependencies
        queue = deque([task for task, degree in in_degree.items() if degree == 0])
        order = []
        
        while queue:
            task = queue.popleft()
            order.append(task)
            
            # Reduce in-degree for dependent tasks
            for dependent in self.graph.get(task, []):
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)
        
        if len(order) != len(self.tasks):
            raise DAGError("Failed to compute execution order (cycle detected)")
        
        return order
    
    def visualize(self) -> str:
        """Generate a Mermaid diagram of the DAG."""
        lines = ["```mermaid", "graph TD"]
        
        # Add nodes
        for task_name in self.tasks:
            lines.append(f'    {task_name}["{task_name}"]')
        
        # Add edges
        for task_name, task in self.tasks.items():
            for dep in task.dependencies:
                lines.append(f"    {dep} --> {task_name}")
        
        lines.append("```")
        return "\n".join(lines)
    
    def get_parallelizable_groups(self) -> List[List[str]]:
        """
        Identify tasks that can run in parallel.
        
        Returns:
            List of task groups, where each group can run in parallel
        """
        order = self.get_execution_order()
        in_degree = {task: len(self.tasks[task].dependencies) for task in self.tasks}
        
        groups = []
        remaining = set(order)
        
        while remaining:
            # Find all tasks with no remaining dependencies
            ready = [
                task for task in remaining
                if all(dep not in remaining for dep in self.tasks[task].dependencies)
            ]
            
            if ready:
                groups.append(ready)
                remaining -= set(ready)
            else:
                break  # Should not happen if DAG is valid
        
        return groups


def main():
    """Test the DAG builder."""
    from core.rdf_parser import RDFParser
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python dag.py <workflow.ttl>")
        sys.exit(1)
    
    parser = RDFParser()
    tasks = parser.parse(sys.argv[1])
    
    dag = DAG()
    for task in tasks:
        dag.add_task(task)
    
    try:
        dag.validate()
        print("✓ DAG is valid")
        
        order = dag.get_execution_order()
        print(f"\nExecution order: {' → '.join(order)}")
        
        print("\n" + dag.visualize())
        
        groups = dag.get_parallelizable_groups()
        print(f"\nParallelizable groups:")
        for i, group in enumerate(groups, 1):
            print(f"  Level {i}: {', '.join(group)}")
        
    except DAGError as e:
        print(f"✗ DAG validation failed: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
