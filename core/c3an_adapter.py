"""
C3AN Adapter Module

Converts C3AN Platform JSON workflow definitions to SymFlow RDF Turtle format.
Uses a "Convention over Configuration" approach:
- Agent Name: derived from ID
- Script Path: tests/agents/{id}.sh
- Inputs: Derived from dependencies (output/{dep}.json)
- Outputs: output/{id}.json
"""
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from rdflib import Graph, Namespace, RDF, Literal, URIRef

class C3ANAdapter:
    """Adapter for converting C3AN JSON to RDF using pure conventions."""
    
    def __init__(self):
        self.SYMFLOW = Namespace("http://symflow.org/workflow#")
        self.RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")
        # Registry removed - strictly using conventions now

    def convert_to_ttl(self, input_path: str, output_path: Optional[str] = None) -> str:
        """
        Convert a C3AN JSON file to an RDF Turtle file.
        
        Args:
            input_path: Path to input JSON file
            output_path: Optional path for output TTL file. If None, uses input filename with .ttl extension.
            
        Returns:
            Path to the generated TTL file as a string
        """
        input_file = Path(input_path)
        if not input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
            
        if output_path:
            output_file = Path(output_path)
        else:
            output_file = input_file.with_suffix('.ttl')

        # Load C3AN JSON
        with open(input_file, 'r') as f:
            data = json.load(f)

        g = Graph()
        g.bind("", self.SYMFLOW)
        g.bind("rdfs", self.RDFS)

        # Create Workflow Node
        workflow_node = self.SYMFLOW["C3ANWorkflow"]
        g.add((workflow_node, RDF.type, self.SYMFLOW.Workflow))
        g.add((workflow_node, self.RDFS.label, Literal(f"Imported Plan: {data.get('plan_id', 'unknown')}")))
        
        task_nodes = []
        
        # Process Graph connections to build dependencies map
        agent_ids = set()
        dependencies = {} # target -> list of sources
        
        # Check tool bindings to maybe enhance description
        tool_bindings = data.get("tool_bindings", {})

        for triple in data.get("triples", []):
            if "from" not in triple or "to" not in triple:
                print(f"⚠️  Skipping malformed triple: {triple}")
                continue
                
            src = triple["from"]
            dst = triple["to"]
            op = triple.get("op", "seq")
            
            agent_ids.add(src)
            agent_ids.add(dst)
            
            if dst not in dependencies:
                dependencies[dst] = []
            
            # Store source and operation type for context
            dependencies[dst].append({"source": src, "op": op})

        # Create RDF Triples for each unique agent
        for agent_id in agent_ids:
            # --- CONVENTION LOGIC ---
            # 1. Sanitize ID
            sanitized_name = agent_id.replace(" ", "_").replace("-", "_").lower()
            
            # 2. Determine Script Path
            # Convention: tests/agents/{sanitized_name}.sh
            agent_script = f"tests/agents/{sanitized_name}.sh"
            
            # 3. Determine Inputs/Outputs
            # Output: output/{sanitized_name}.json
            my_output = f"output/{sanitized_name}.json"
            
            # Inputs: specific inputs inferred from dependencies
            current_inputs = []
            deps = dependencies.get(agent_id, [])
            
            dependency_descriptions = []

            for dep in deps:
                source_id = dep["source"]
                op_type = dep["op"]
                
                src_sanitized = source_id.replace(" ", "_").replace("-", "_").lower()
                # Convention: We consume the output of our dependency
                current_inputs.append(f"output/{src_sanitized}.json")
                dependency_descriptions.append(f"{op_type} from {source_id}")
            
            # If no dependencies, we are a root node.
            # Convention: We need some start usage data
            if not deps:
                current_inputs.append(f"data/{sanitized_name}_input.txt")
                
            # 4. Enhance Description with Tools and Ops
            bound_tools = tool_bindings.get(agent_id, [])
            desc_parts = [f"Agent: {agent_id}"]
            if bound_tools:
                desc_parts.append(f"Tools: {', '.join(bound_tools)}")
            if dependency_descriptions:
                desc_parts.append(f"Flow: {', '.join(dependency_descriptions)}")
            
            desc = " | ".join(desc_parts)
            
            # --- BUILD RDF ---
            safe_uri_id = agent_id.replace(" ", "_")
            task_uri = self.SYMFLOW[safe_uri_id]
            task_nodes.append(task_uri)
            
            g.add((task_uri, RDF.type, self.SYMFLOW.Task))
            g.add((task_uri, self.RDFS.label, Literal(agent_id.replace("-", " ").title())))
            g.add((task_uri, self.SYMFLOW.agent, Literal(agent_script)))
            g.add((task_uri, self.SYMFLOW.agentConvention, Literal("args")))
            g.add((task_uri, self.SYMFLOW.description, Literal(desc)))
            
            # Add inputs
            for inp in current_inputs:
                g.add((task_uri, self.SYMFLOW.input, Literal(inp)))
                
            # Add outputs
            g.add((task_uri, self.SYMFLOW.output, Literal(my_output)))
                
            # Add dependencies
            for dep in deps:
                 source_id = dep["source"]
                 source_uri = self.SYMFLOW[source_id.replace(" ", "_")]
                 g.add((task_uri, self.SYMFLOW.dependsOn, source_uri))

        # Link tasks to workflow
        for task_uri in task_nodes:
            g.add((workflow_node, self.SYMFLOW.hasTask, task_uri))

        g.serialize(destination=output_file, format='turtle')
        print(f"✓ Converted C3AN JSON to RDF (Generic Mode): {output_file}")
        
        return str(output_file)

def main():
    if len(sys.argv) < 2:
        print("Usage: python c3an_adapter.py <triples.json> [output.ttl]")
        sys.exit(1)
        
    adapter = C3ANAdapter()
    adapter.convert_to_ttl(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

if __name__ == "__main__":
    main()
