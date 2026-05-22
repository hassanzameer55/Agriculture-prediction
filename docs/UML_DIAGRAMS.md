# UML Diagrams

## Use Case Diagram

```mermaid
flowchart LR
    Farmer["Farmer / Farm Manager"]
    Expert["Agricultural Expert"]
    Upload["Upload CSV Dataset"]
    Train["Train ML Models"]
    Predict["Run Farm Prediction"]
    Analyze["View Analytics"]
    Report["Generate Reports"]
    Recommend["Receive Recommendations"]

    Farmer --> Upload
    Farmer --> Predict
    Farmer --> Report
    Expert --> Train
    Expert --> Analyze
    Predict --> Recommend
```

## Class Diagram

```mermaid
classDiagram
    class AgricultureDatasetLoader {
        +load_csv(path)
        +clean(df)
        +derive_crop_health(df)
    }
    class ModelTrainer {
        +train_all(df) ModelBundle
    }
    class ModelBundle {
        +health_model
        +similarity_model
        +yield_model
        +metrics
        +save(path)
        +load(path)
    }
    class DecisionTreeHealthModel {
        +train(df)
        +evaluate(df)
        +predict(df)
        +feature_importance()
    }
    class KNNSimilarityModel {
        +train(df)
        +find_similar(df)
        +productivity_segment(df)
    }
    class LinearYieldModel {
        +train(df)
        +evaluate(df)
        +predict(df)
    }
    class PredictionEngine {
        +predict(input_data)
    }
    class RecommendationEngine {
        +generate(input_df, health, yield, neighbors, cluster)
    }

    AgricultureDatasetLoader --> ModelTrainer
    ModelTrainer --> ModelBundle
    ModelBundle *-- DecisionTreeHealthModel
    ModelBundle *-- KNNSimilarityModel
    ModelBundle *-- LinearYieldModel
    PredictionEngine --> ModelBundle
    PredictionEngine --> RecommendationEngine
```

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant GUI
    participant Loader
    participant Trainer
    participant Bundle
    participant Engine
    participant Recommender

    User->>GUI: Upload CSV
    GUI->>Loader: load_csv(path)
    Loader-->>GUI: cleaned dataset + validation report
    User->>GUI: Train models
    GUI->>Trainer: train_all(dataset)
    Trainer-->>GUI: ModelBundle
    GUI->>Bundle: save()
    User->>GUI: Run prediction
    GUI->>Engine: predict(input)
    Engine->>Bundle: health, neighbors, yield
    Engine->>Recommender: generate(...)
    Recommender-->>Engine: recommendations
    Engine-->>GUI: unified prediction
```

## Activity Diagram

```mermaid
flowchart TD
    A["Start"] --> B["Load CSV"]
    B --> C{"Valid Dataset?"}
    C -- No --> D["Show Validation Error"]
    C -- Yes --> E["Clean and Preprocess"]
    E --> F["Train Decision Tree"]
    E --> G["Train KNN"]
    E --> H["Train Linear Regression"]
    F --> I["Evaluate and Save Bundle"]
    G --> I
    H --> I
    I --> J["Accept Farm Input"]
    J --> K["Run Unified Prediction"]
    K --> L["Generate Recommendations"]
    L --> M["Visualize and Report"]
    M --> N["End"]
```

## Component Diagram

```mermaid
flowchart TB
    UI["PySide6 GUI"]
    CLI["CLI Scripts"]
    Data["Data Layer"]
    Prep["Preprocessing Pipeline"]
    Models["ML Model Services"]
    Engine["Prediction Engine"]
    Rec["Recommendation Engine"]
    Viz["Visualization Engine"]
    Reports["Reporting System"]
    Storage["Joblib Model Storage"]

    UI --> Data
    CLI --> Data
    Data --> Prep
    Prep --> Models
    Models --> Storage
    UI --> Engine
    CLI --> Engine
    Engine --> Models
    Engine --> Rec
    Engine --> Viz
    Engine --> Reports
```
