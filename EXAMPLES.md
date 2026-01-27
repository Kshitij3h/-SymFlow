# SymFlow Example Workflows

This directory contains a collection of example workflows demonstrating various capabilities of the SymFlow engine. These examples are located in `tests/workflows/`.

## 1. Data Science Pipeline
**File:** `tests/workflows/data_science_pipeline.ttl`

A classic machine learning workflow demonstrating sequential processing with data dependencies.

**Flow:**
```mermaid
graph LR
    LoadData --> CleanData
    CleanData --> EngineerFeatures
    EngineerFeatures --> TrainModel
    TrainModel --> EvaluateModel
```

**Key Features:**
- Sequential dependencies
- Data passing between agents
- Typical ML lifecycle stages

## 2. Document Processing (RAG) Pipeline
**File:** `tests/workflows/document_processing_pipeline.ttl`

A Retrieval-Augmented Generation (RAG) preparation pipeline.

**Flow:**
```mermaid
graph LR
    ExtractPDF --> ChunkText
    ChunkText --> GenerateEmbeddings
    GenerateEmbeddings --> StoreVectors
    StoreVectors --> QuerySystem
```

**Key Features:**
- Text processing operations
- Vector database integration
- demonstrating "Hybrid" agent convention (std-out + args)

## 3. Parallel ETL Pipeline
**File:** `tests/workflows/etl_parallel_pipeline.ttl`

Demonstrates SymFlow's ability to handle parallel execution paths automatically.

**Flow:**
```mermaid
graph LR
    ExtractAPI --> TransformAPI
    ExtractDB --> TransformDB
    ExtractFiles --> TransformFiles
    
    TransformAPI --> MergeData
    TransformDB --> MergeData
    TransformFiles --> MergeData
    
    MergeData --> LoadToDB
```

**Key Features:**
- **Parallelism**: 3 independent extraction/transformation branches
- **Synchronization**: `MergeData` waits for all 3 branches to complete
- **Optimization**: SymFlow's DAG analyzer identifies these parallel improvement opportunities

## 4. LLM Content Pipeline
**File:** `tests/workflows/llm_content_pipeline.ttl`

A workflow for generating and refining content using LLMs.

**Flow:**
```mermaid
graph LR
    TopicResearch --> OutlineGeneration
    OutlineGeneration --> DraftContent
    DraftContent --> ReviewContent
    ReviewContent --> FinalPolish
```

## 5. System Monitoring Pipeline
**File:** `tests/workflows/monitoring_pipeline.ttl`

A continuous monitoring and alerting workflow.

**Flow:**
```mermaid
graph LR
    CollectMetrics --> AnalyzeTrends
    AnalyzeTrends --> DetectAnomalies
    DetectAnomalies --> AlertAdmin
```

## 6. C3AN Platform Examples (JSON & TTL)
**Files:** `tests/workflows/c3an workflow[1-4].json`

These examples demonstrate the integration with the **C3AN Visual Platform**. They originate as JSON files exported from the visual tool and are automatically converted to RDF by SymFlow.

**Example Flow (Workflow 3):**
```mermaid
graph TD
    FusionModel --> RAGRetriever
    ConversationalChatbot --> RAGRetriever
    ConversationalChatbot --> AnomalyPredictor
    RAGRetriever --> VisionInspector
    RAGRetriever --> ManualsGuide
    VisionInspector --> TimeSeriesAnalyzer
```

**Key Features:**
- **Interoperability**: JSON -> RDF conversion
- **Complex Branching**: Multiple inputs and fan-out patterns
- **Tool Bindings**: Agents bound with specific tools (e.g., "CNN Model", "Vector DB")

## 7. Broken Workflow (Validation Test)
**File:** `tests/workflows/broken_workflow.ttl`

An intentionally invalid workflow to demonstrate SymFlow's **Language Action Model (LAM)** validation capabilities.

**Guaranteed Errors:**
- Missing dependencies
- Circular references (if configured)
- Invalid agent paths

**Usage:**
Run this to see how SymFlow blocks functionality when rules are violated:
```bash
python3 symflow.py tests/workflows/broken_workflow.ttl
```
