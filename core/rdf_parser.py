"""
RDF Parser for SymFlow Workflow Definitions

Parses RDF/Turtle workflow files and extracts task metadata.
"""
from dataclasses import dataclass, field
from typing import List, Optional
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef


@dataclass
class Task:
    """Represents a workflow task with dependencies and I/O specifications."""
    name: str
    agent: str
    dependencies: List[str] = field(default_factory=list)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    agent_convention: str = "args"  # How agent expects arguments: "args", "stdout", or "hybrid"
    
    def __repr__(self):
        return f"Task({self.name}, agent={self.agent}, deps={self.dependencies})"


class RDFParser:
    """Parser for RDF workflow definitions."""
    
    def __init__(self):
        # Define SymFlow namespace
        self.SYMFLOW = Namespace("http://symflow.org/workflow#")
        
    def parse(self, rdf_file: str) -> List[Task]:
        """
        Parse an RDF workflow file and extract tasks.
        
        Args:
            rdf_file: Path to RDF/Turtle workflow file
            
        Returns:
            List of Task objects
            
        Raises:
            FileNotFoundError: If RDF file doesn't exist
            ValueError: If RDF is malformed or missing required fields
        """
        rdf_path = Path(rdf_file)
        if not rdf_path.exists():
            raise FileNotFoundError(f"Workflow file not found: {rdf_file}")
        
        # Load RDF graph
        g = Graph()
        try:
            g.parse(rdf_path, format='turtle')
        except Exception as e:
            raise ValueError(f"Failed to parse RDF file: {e}")
        
        # Extract tasks
        tasks = []
        task_type = self.SYMFLOW.Task
        
        for task_uri in g.subjects(RDF.type, task_type):
            task = self._extract_task(g, task_uri)
            tasks.append(task)
        
        if not tasks:
            raise ValueError("No tasks found in workflow definition")
        
        return tasks
    
    def _extract_task(self, graph: Graph, task_uri: URIRef) -> Task:
        """Extract a single task from the RDF graph."""
        # Get task name from URI fragment or local name
        name = str(task_uri).split('#')[-1].split('/')[-1]
        
        # Extract agent (required)
        agent = self._get_single_value(graph, task_uri, self.SYMFLOW.agent)
        if not agent:
            raise ValueError(f"Task {name} missing required 'agent' property")
        
        # Extract dependencies
        dependencies = []
        for dep_uri in graph.objects(task_uri, self.SYMFLOW.dependsOn):
            dep_name = str(dep_uri).split('#')[-1].split('/')[-1]
            dependencies.append(dep_name)
        
        # Extract inputs
        inputs = list(graph.objects(task_uri, self.SYMFLOW.input))
        inputs = [str(i) for i in inputs]
        
        # Extract outputs
        outputs = list(graph.objects(task_uri, self.SYMFLOW.output))
        outputs = [str(o) for o in outputs]
        
        # Extract agent convention (optional, defaults to "args")
        convention = self._get_single_value(graph, task_uri, self.SYMFLOW.agentConvention)
        if convention and convention not in ["args", "stdout", "hybrid"]:
            raise ValueError(f"Task {name}: invalid agentConvention '{convention}'. Must be 'args', 'stdout', or 'hybrid'")
        
        return Task(
            name=name,
            agent=agent,
            dependencies=dependencies,
            inputs=inputs,
            outputs=outputs,
            agent_convention=convention or "args"  # Default to "args"
        )
    
    def _get_single_value(self, graph: Graph, subject: URIRef, predicate: URIRef) -> Optional[str]:
        """Get a single string value from the graph."""
        values = list(graph.objects(subject, predicate))
        if not values:
            return None
        return str(values[0])


def main():
    """Test the RDF parser."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python rdf_parser.py <workflow.ttl>")
        sys.exit(1)
    
    parser = RDFParser()
    tasks = parser.parse(sys.argv[1])
    
    print(f"Parsed {len(tasks)} tasks:")
    for task in tasks:
        print(f"  {task}")


if __name__ == '__main__':
    main()
