Personalized Health Recommendation System
1. Project Overview

The Personalized Health Recommendation System is a machine learning-based health application designed to predict multiple health risk scores from a person's health, lifestyle, demographic, and medical-history information.

The system uses a dataset containing health-related information and five predefined health risk scores as target variables.

The machine learning component predicts:

Diabetes Risk Score
Hypertension Risk Score
Heart Disease Risk Score
Obesity Risk Score
Cholesterol Risk Score

The predicted risk scores will later be used as inputs to a personalized recommendation system. The recommendation component will generate lifestyle recommendations through an API-based approach rather than relying on manually hard-coded rules.

The final system is planned to be integrated into a web application where users can enter their health information and receive their predicted health risk scores and personalized lifestyle recommendations.

2. Problem Statement

Many people have access to health information, but they may not have a clear understanding of how their lifestyle and health characteristics relate to different health risks.

Traditional health applications may provide general advice such as:

Exercise regularly
Eat a healthy diet
Sleep sufficiently
Avoid smoking
Maintain a healthy weight

However, these recommendations are often generic and do not consider the individual's different health characteristics and predicted risks.

Therefore, this project aims to develop a machine learning-based system that can:

Analyze an individual's health and lifestyle information.
Predict multiple health risk scores.
Identify the individual's different risk areas.
Use the predicted risks as input for a personalized recommendation component.
Provide recommendations that are more relevant to the individual.
3. Main Project Goal

The main goal of this project is to develop a machine learning pipeline that can predict five health risk scores from user health information.

The complete planned system is:

User Health Information
        |
        v
Data Validation
        |
        v
Feature Engineering
        |
        v
Preprocessing
        |
        v
Machine Learning Models
        |
        v
Five Health Risk Scores
        |
        v
Recommendation API
        |
        v
Personalized Lifestyle Recommendations
        |
        v
Web Application
4. Dataset

The project uses the following Kaggle dataset:

Health Risk Predictor Dataset

Dataset source:

https://www.kaggle.com/datasets/tanyamishra260/health-risk-predictor-dataset

The dataset contains:

97,297 records
33 columns
28 input features
5 target variables

The five target variables are:

diabetes_risk_score
hypertension_risk_score
heart_disease_risk_score
obesity_risk_score
cholesterol_risk_score

The target scores represent health risk scores on a 0–100 scale in the dataset.

Important: These model outputs are predictions of the dataset's risk-score variables. They are not medical diagnoses and should not be treated as a substitute for professional medical advice.

5. Input Features

The dataset contains health, demographic, lifestyle, and medical-history information.

Examples of important input variables include:

Demographic Information
Age
Gender
Employment status
Body Measurements
BMI
Blood Pressure
Systolic blood pressure
Diastolic blood pressure
Glucose Measurements
Fasting glucose
Postprandial glucose
Cholesterol Measurements
Total cholesterol
HDL cholesterol
Lifestyle Information
Physical activity
Sleep
Smoking status
Diet-related information
Other lifestyle variables
Medical History

The dataset also contains information related to previous health conditions and family history.

These variables are used as input features for predicting the five risk scores.

6. Target Variables

The project has five target variables.

6.1 Diabetes Risk Score
diabetes_risk_score

This target represents the diabetes-related risk score provided by the dataset.

The model learns relationships between health characteristics such as glucose measurements, BMI, lifestyle factors, age, and other variables and the diabetes risk score.

6.2 Hypertension Risk Score
hypertension_risk_score

This target represents the hypertension-related risk score.

Relevant input information includes blood pressure measurements, age, BMI, lifestyle factors, and other health characteristics.

6.3 Heart Disease Risk Score
heart_disease_risk_score

This target represents the heart-disease-related risk score.

The model learns relationships between factors such as age, blood pressure, smoking status, cholesterol measurements, lifestyle variables, and other health information.

6.4 Obesity Risk Score
obesity_risk_score

This target represents the obesity-related risk score.

BMI, physical activity, lifestyle characteristics, and other health information can contribute to the prediction.

6.5 Cholesterol Risk Score
cholesterol_risk_score

This target represents the cholesterol-related risk score.

Cholesterol measurements and other health and lifestyle characteristics are used by the model.

7. Why Five Target Variables?

The project is designed as a multi-target health risk prediction system.

Instead of predicting only one condition:

User Data
   ↓
Diabetes Risk

the system predicts multiple risks:

                    ┌── Diabetes Risk
                    │
                    ├── Hypertension Risk
User Health Data ───┼── Heart Disease Risk
                    │
                    ├── Obesity Risk
                    │
                    └── Cholesterol Risk

This makes the system more suitable for personalized health analysis because an individual may have different levels of risk across different areas.

For example:

Diabetes        → 25
Hypertension    → 62
Heart Disease   → 41
Obesity         → 73
Cholesterol     → 55

The recommendation component can then consider the overall risk profile rather than only one health condition.

8. Machine Learning Pipeline

The machine learning component was developed through nine notebooks.

01_Data_Understanding
        ↓
02_Data_Cleaning
        ↓
03_EDA
        ↓
04_Feature_Engineering
        ↓
05_Preprocessing_Pipeline
        ↓
06_Model_Training
        ↓
07_Model_Evaluation
        ↓
08_Save_Model
        ↓
09_Prediction_Test

Each stage has a specific purpose.

9. Notebook 01 - Data Understanding

File:

01_Data_Understanding.ipynb
Objective

The purpose of this notebook was to understand the structure and quality of the original dataset before performing any processing.

Main activities

The dataset was loaded using Pandas.

df = pd.read_csv("../data/raw/health_risk_dataset.csv")

The following were examined:

Dataset shape
Column names
Data types
Missing values
Duplicate records
Statistical summaries
Numerical columns
Categorical columns
Target variables
Dataset size

The dataset contains:

Rows: 97,297
Columns: 33

The five target variables were explicitly identified.

target_columns = [
    "diabetes_risk_score",
    "hypertension_risk_score",
    "heart_disease_risk_score",
    "obesity_risk_score",
    "cholesterol_risk_score"
]
Why this step was necessary

Before building a machine learning model, it is necessary to understand:

What data is available?
Which columns are inputs?
Which columns are targets?
Which variables are numerical?
Which variables are categorical?
Are there missing values?
Are there duplicate records?

This prevents incorrect assumptions during later stages.

10. Notebook 02 - Data Cleaning

File:

02_Data_Cleaning.ipynb
Objective

The purpose of this notebook was to validate and clean the dataset.

The following checks were performed:

Missing values
Duplicate records
Data types
Age values
BMI values
Blood pressure values
Categorical values
Category frequencies
Target variables
Target ranges
Missing values

The dataset was checked for missing values.

The result was:

Total missing values: 0

Therefore, no missing-value imputation was required.

Duplicate records

Duplicate rows were checked.

The result was:

Duplicate rows: 0

Therefore, no duplicate rows were removed.

Data validation

Important health-related variables were inspected for suspicious values.

Examples:

Age
BMI
Systolic BP
Diastolic BP

Categorical variables were also inspected to understand their possible values and frequencies.

Output

The validated dataset was saved as:

data/interim/clean_health_data.csv
11. Notebook 03 - Exploratory Data Analysis

File:

03_EDA.ipynb
Objective

The purpose of EDA was to understand the characteristics and relationships within the cleaned dataset.

The following analyses were performed:

Numerical variable distributions
Categorical variable distributions
Outlier analysis
Target variable distributions
Correlation analysis
Feature-target relationships
11.1 Numerical Variable Analysis

Histograms were used to examine numerical variables.

This helped identify:

Distribution shape
Concentration of values
Possible skewness
Unusual observations
11.2 Categorical Variable Analysis

Count plots were used to examine categorical variables.

This helped identify:

Available categories
Category frequencies
Potentially imbalanced categories
11.3 Outlier Analysis

Boxplots were used to identify potential outliers.

An important decision was made:

Potential outliers were not automatically removed.

This is because unusual health measurements may represent valid real-world observations.

For example, a person may legitimately have:

High BMI
High blood pressure
High cholesterol
Unusual glucose measurements

Automatically removing these observations could remove important health-risk cases from the dataset.

12. Target Variable Analysis

The five target variables were analyzed using:

Descriptive statistics
Histograms
Boxplots

This helped understand the distribution of the five health risk scores.

13. Correlation Analysis

A correlation matrix was created for numerical variables.

This was used to investigate relationships between:

Input Features ↔ Input Features

and:

Input Features ↔ Target Variables

Feature-target correlations were also visualized.

This helped identify potentially important relationships before model training.

14. Feature-Target Relationship Analysis

Several relationships were specifically investigated.

Examples include:

BMI → Obesity Risk
Fasting Glucose → Diabetes Risk
Age → Heart Disease Risk
Smoking Status → Heart Disease Risk
Physical Activity → Obesity Risk
Sleep → Diabetes Risk

These analyses helped provide an understanding of how different health and lifestyle variables relate to the target risk scores.

15. Notebook 04 - Feature Engineering

File:

04_Feature_Engineering.ipynb
Objective

The purpose of feature engineering was to create additional meaningful variables from existing health measurements.

The original five target variables were separated from the input features.

X = Input Features
y = Five Target Variables

The project does not create artificial target variables.

The dataset already provides the five target variables.

Feature engineering is used to create better input features, not to create the targets.

16. Engineered Features

Six new features were created.

16.1 Pulse Pressure
pulse_pressure =
systolic_bp - diastolic_bp

This provides an additional representation of blood pressure.

16.2 BMI Category

BMI was converted into a categorical variable:

BMI < 18.5
    → Underweight

18.5–24.9
    → Normal

25–29.9
    → Overweight

30+
    → Obese

This gives the model both:

Numerical BMI

and:

Categorical BMI Category
16.3 Mean Arterial Pressure

The following formula was used:

MAP =
Diastolic BP +
(Systolic BP - Diastolic BP) / 3

This provides another representation of blood pressure.

16.4 Physical Activity Hours per Week

The original physical activity measurement was converted from minutes to hours:

physical_activity_hours_per_week =
physical_activity_minutes_per_week / 60
16.5 Glucose Difference

The difference between postprandial and fasting glucose was calculated:

glucose_difference =
glucose_postprandial - glucose_fasting
16.6 Total-to-HDL Cholesterol Ratio

The following ratio was calculated:

total_to_hdl_ratio =
cholesterol_total / hdl_cholesterol

This provides a derived cholesterol-related feature.

17. Feature Validation

The newly created features were checked for:

Missing values
Infinite values
Statistical properties
Feature correlations
Feature-target correlations

The final feature set was saved as:

data/processed/final_features.csv

The target variables were saved separately as:

data/processed/targets.csv

The feature column names were also saved for use during future prediction:

models/feature_columns.pkl
18. Notebook 05 - Preprocessing Pipeline

File:

05_Preprocessing_Pipeline.ipynb
Objective

The purpose of this notebook was to prepare the engineered features for machine learning.

The main steps were:

Load engineered features.
Load target variables.
Identify numerical features.
Identify categorical features.
Split the dataset into training and testing sets.
Scale numerical features.
Encode categorical features.
Build a reusable preprocessing pipeline.
Save the pipeline.
19. Train-Test Split

The dataset was divided into:

80% → Training data
20% → Testing data

using:

train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

The training data is used to learn the models.

The testing data is used to evaluate model performance on unseen data.

20. Numerical Feature Preprocessing

Numerical features were processed using:

StandardScaler()

Standardization transforms numerical features so that they are on a comparable scale.

This is especially useful for models such as:

Linear Regression
Ridge Regression
21. Categorical Feature Preprocessing

Categorical features were processed using:

OneHotEncoder(
    handle_unknown="ignore"
)

Categorical variables cannot directly be provided to most machine learning algorithms as text.

One-hot encoding converts categories into numerical representations.

handle_unknown="ignore" is important for future users because a new category that was not present during training will not cause the entire prediction process to fail.

22. ColumnTransformer

A ColumnTransformer was used to apply different transformations to different feature types.

Numerical Features
        ↓
StandardScaler

Categorical Features
        ↓
OneHotEncoder

These transformations were combined into one preprocessing pipeline.

The preprocessing pipeline was saved so that exactly the same transformations can be applied to new users later.

23. Notebook 06 - Model Training

File:

06_Model_Training.ipynb
Objective

The purpose of this notebook was to train multiple regression algorithms and compare their performance.

The project predicts continuous risk scores from 0–100.

Therefore, regression algorithms were selected.

The following models were experimented with:

Linear Regression
Ridge Regression
Random Forest Regressor
Gradient Boosting Regressor
Extra Trees Regressor
24. Multi-Output Regression

The system has five target variables.

Therefore, the project uses a multi-output regression approach.

Conceptually:

Input Features
       |
       v
Machine Learning Model
       |
       +----> Diabetes Risk
       |
       +----> Hypertension Risk
       |
       +----> Heart Disease Risk
       |
       +----> Obesity Risk
       |
       +----> Cholesterol Risk

Some models naturally support multiple outputs, while models such as Gradient Boosting were wrapped using:

MultiOutputRegressor
25. Models Used
Linear Regression

Linear Regression provides a simple baseline model.

It attempts to model the relationship between input variables and target values using linear relationships.

Ridge Regression

Ridge Regression is an extension of Linear Regression that applies regularization.

It can be useful when input features are correlated with each other.

Random Forest Regressor

Random Forest uses multiple decision trees and combines their predictions.

It can model nonlinear relationships and interactions between variables.

Gradient Boosting Regressor

Gradient Boosting builds models sequentially, with each model attempting to improve upon previous errors.

It is effective for many structured/tabular datasets.

Extra Trees Regressor

Extra Trees is an ensemble tree-based algorithm that introduces additional randomness when constructing decision trees.

It can capture nonlinear relationships without requiring explicit mathematical relationships between features and targets.

26. Notebook 07 - Model Evaluation

File:

07_Model_Evaluation.ipynb
Objective

The purpose of this notebook was to evaluate the trained models using the test dataset.

Three evaluation metrics were used:

MAE
RMSE
R²
27. Mean Absolute Error

MAE represents the average absolute difference between the actual and predicted values.

Conceptually:

MAE = average(|actual - predicted|)

Lower MAE is better.

For example:

MAE = 2

means that predictions are, on average, approximately 2 risk-score points away from the actual values.

28. Root Mean Squared Error

RMSE gives greater importance to larger prediction errors.

Lower RMSE is better.

It is useful for identifying whether the model occasionally makes large prediction errors.

29. R² Score

R² measures how much of the variation in the target variable is explained by the model.

A value closer to 1 indicates stronger predictive performance.

For example:

R² = 0.95

means the model explains approximately 95% of the variation in the target under the evaluation setup.

30. Model Evaluation Results

The evaluation produced the following best-model results for the five target variables:

Target Variable	Best Model	MAE	RMSE	R²
Diabetes Risk	Linear Regression	1.714473	2.170258	0.961087
Hypertension Risk	Ridge Regression	2.018995	2.533213	0.960430
Heart Disease Risk	Gradient Boosting	3.292623	4.178837	0.926755
Obesity Risk	Gradient Boosting	1.267963	1.592833	0.979284
Cholesterol Risk	Gradient Boosting	0.930187	1.173354	0.991975

The best model is therefore selected per target variable, rather than forcing one model to predict all five risks.

31. Final Model Selection

Based on the evaluation results:

Diabetes Risk
    → Linear Regression

Hypertension Risk
    → Ridge Regression

Heart Disease Risk
    → Gradient Boosting

Obesity Risk
    → Gradient Boosting

Cholesterol Risk
    → Gradient Boosting

This approach allows each target to use the model that performed best for that specific risk score.

32. Notebook 08 - Save Model

File:

08_Save_Model.ipynb
Objective

The purpose of this notebook was to prepare and save the final selected models and preprocessing components for future predictions.

Instead of retraining the models every time a user makes a prediction, the trained models are saved to disk.

The preprocessing pipeline is also saved.

Other supporting information such as feature names and final model information is stored for use during prediction.

33. Why Save the Models?

Without saving the models:

New User
   ↓
Train Model
   ↓
Predict

would be inefficient and incorrect for a deployed application.

Instead, the final system should work as:

Training Phase
     ↓
Train Models
     ↓
Save Models
     ↓
----------------
Prediction Phase
     ↓
Load Models
     ↓
New User
     ↓
Prediction

This makes the system suitable for future API and web application integration.

34. Notebook 09 - Prediction Test

File:

09_Prediction_Test.ipynb
Objective

The final notebook tests whether the complete ML prediction pipeline works correctly with new input data.

The pipeline performs:

New Health Information
        ↓
Feature Engineering
        ↓
Feature Alignment
        ↓
Saved Preprocessing Pipeline
        ↓
Saved ML Models
        ↓
Five Risk Scores

35. New User Prediction

The prediction pipeline accepts health information without the five target variables.

The system calculates the engineered features:

pulse_pressure
bmi_category
mean_arterial_pressure
physical_activity_hours_per_week
glucose_difference
total_to_hdl_ratio

The data is then passed through the saved preprocessing pipeline.

Finally, the selected models generate the five risk scores.

36. Prediction Output

The final system produces:

Diabetes Risk Score
Hypertension Risk Score
Heart Disease Risk Score
Obesity Risk Score
Cholesterol Risk Score

Each prediction is expected to represent the risk-score scale used by the dataset.

The predictions are also checked for:

Missing values
Infinite values
Invalid prediction values
Expected score range

37. Complete Machine Learning Workflow

The complete ML workflow can be summarized as:

                    RAW DATASET
                         |
                         v
             01 - Data Understanding
                         |
                         v
                02 - Data Cleaning
                         |
                         v
                     03 - EDA
                         |
                         v
              04 - Feature Engineering
                         |
                         v
             05 - Preprocessing Pipeline
                         |
                         v
                Train/Test Split
                    /       \
                   /         \
                  v           v
             Training       Testing
                Data          Data
                  |             |
                  v             |
             06 - Training      |
                  |              |
                  v              |
              ML Models          |
                  |              |
                  └──────┬───────┘
                         v
                 07 - Evaluation
                         |
                         v
                 Best Model Selection
                         |
                         v
                  08 - Save Models
                         |
                         v
                 09 - Prediction Test
                         |
                         v
                  Five Risk Scores

38. End-to-End Example

Suppose a user provides information such as:

Age
BMI
Blood Pressure
Glucose
Cholesterol
Physical Activity
Sleep
Smoking Status
Diet
Medical History
...

The system first processes the information.

Step 1 — Feature Engineering

For example:

Systolic BP = 130
Diastolic BP = 80

The system calculates:

Pulse Pressure = 130 - 80
               = 50

Other derived features are also calculated.

Step 2 — Preprocessing

Numerical variables are standardized.

Categorical variables are one-hot encoded.

Step 3 — Prediction

The selected models generate:

Diabetes        → predicted score
Hypertension    → predicted score
Heart Disease   → predicted score
Obesity         → predicted score
Cholesterol     → predicted score
Step 4 — Risk Profile

The five scores together form the user's health risk profile.

                User Risk Profile

Diabetes        ███████
Hypertension    ███████████
Heart Disease   █████
Obesity         ████████████
Cholesterol     ████████

The actual visualization will be implemented later in the web application.

39. What Problem Does the ML Component Solve?

The ML component solves the health risk prediction problem.

It answers:

Given a person's available health, lifestyle, demographic, and medical-history information, what are the predicted values of their five health risk scores?

The ML component does not directly solve the recommendation problem.

Instead:

ML Component
     ↓
Predict Risk
     ↓
Recommendation Component
     ↓
Generate Personalized Recommendations

This separation is important because prediction and recommendation are two different tasks.

40. Recommendation Component

The next stage of the project is the recommendation system.

The predicted risk scores will become inputs to a recommendation service.

For example:

ML Prediction

Diabetes        → 35
Hypertension    → 72
Heart Disease   → 44
Obesity         → 68
Cholesterol     → 59

These results can be provided to the recommendation component.

The recommendation component can then consider:

Risk scores
User lifestyle
User health characteristics
User preferences
Relevant health information

and generate personalized lifestyle recommendations.

41. Why Not Use a Simple Rule-Based Recommendation System?

A simple rule-based system could be written like:

if bmi > 30:
    recommendation = "Exercise more"

However, this creates a large collection of manually written rules.

For a more flexible system, the project will use an API-based recommendation approach.

The future architecture is:

User
  ↓
Web Application
  ↓
ML Prediction API
  ↓
Five Risk Scores
  ↓
Recommendation API
  ↓
Personalized Recommendations
  ↓
Web Application

The recommendation component is therefore separated from the ML risk prediction component.

42. Future Web Application

After completing the ML component, the project will be extended into a web application.

The planned user flow is:

                 User
                  |
                  v
        Health Information Form
                  |
                  v
          Backend / API
                  |
                  v
        ML Prediction Pipeline
                  |
                  v
          Five Risk Scores
                  |
                  v
       Recommendation API
                  |
                  v
    Personalized Recommendations
                  |
                  v
          Results Dashboard

43. Planned Web Application Features

The future web application can provide:

User Input

Users can enter:

Age
Gender
BMI
Blood pressure
Glucose
Cholesterol
Physical activity
Sleep
Smoking status
Diet information
Medical history
Other required health variables
Risk Dashboard

The application can display:

Diabetes Risk
Hypertension Risk
Heart Disease Risk
Obesity Risk
Cholesterol Risk
Personalized Recommendations

The application can display recommendations generated by the recommendation API.

Risk Profile Visualization

The results can later be represented using:

Bar charts
Risk cards
Radar charts
Progress indicators
Health dashboards

44. Project Architecture

The planned complete architecture is:

                         FRONTEND
                            |
                            v
                    User Health Form
                            |
                            v
                         BACKEND
                            |
             ┌──────────────┴──────────────┐
             |                             |
             v                             v
       ML Prediction                  Recommendation
           Module                         API
             |                             |
             v                             v
       Preprocessing              Personalized Advice
             |
             v
       Trained Models
             |
             v
       Five Risk Scores
             |
             └──────────────┬──────────────┘
                            |
                            v
                     Results Dashboard
45. Current Project Status
Completed

The following machine learning stages have been completed:

 Dataset loading
 Data understanding
 Data validation
 Missing-value checking
 Duplicate checking
 Exploratory Data Analysis
 Outlier analysis
 Target analysis
 Correlation analysis
 Feature engineering
 Feature validation
 Train-test splitting
 Numerical preprocessing
 Categorical preprocessing
 Preprocessing pipeline
 Model training
 Model evaluation
 Model comparison
 Best model selection
 Model saving
 Final prediction testing

46. Current Best Models

The current best models identified from the evaluation are:

Diabetes Risk
→ Linear Regression

Hypertension Risk
→ Ridge Regression

Heart Disease Risk
→ Gradient Boosting

Obesity Risk
→ Gradient Boosting

Cholesterol Risk
→ Gradient Boosting

These models will be used by the final prediction pipeline.

47. Project Folder Structure

The ML project is organized approximately as follows:

Health-Recommendation-System/
│
├── data/
│   ├── raw/
│   │   └── health_risk_dataset.csv
│   │
│   ├── interim/
│   │   └── clean_health_data.csv
│   │
│   └── processed/
│       ├── final_features.csv
│       ├── targets.csv
│       ├── X_train.csv
│       ├── X_test.csv
│       ├── y_train.csv
│       └── y_test.csv
│
├── notebooks/
│   ├── 01_Data_Understanding.ipynb
│   ├── 02_Data_Cleaning.ipynb
│   ├── 03_EDA.ipynb
│   ├── 04_Feature_Engineering.ipynb
│   ├── 05_Preprocessing_Pipeline.ipynb
│   ├── 06_Model_Training.ipynb
│   ├── 07_Model_Evaluation.ipynb
│   ├── 08_Save_Model.ipynb
│   └── 09_Prediction_Test.ipynb
│
├── src/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── feature_engineering.py
│   ├── train_model.py
│   ├── evaluate_model.py
│   ├── predict.py
│   └── utils.py
│
├── models/
│   ├── feature_columns.pkl
│   ├── preprocessing_pipeline.pkl
│   └── final/
│       └── trained final models
│
├── outputs/
│   ├── figures/
│   ├── reports/
│   ├── metrics/
│   └── predictions/
│
├── requirements.txt
├── README.md
└── .gitignore

48. Technologies Used

The machine learning component uses Python.

Main libraries include:

Python
Pandas
NumPy
Matplotlib
Seaborn
Scikit-learn
Joblib
Jupyter Notebook
Pandas

Used for:

Data loading
Data cleaning
Data manipulation
Data analysis
NumPy

Used for:

Numerical operations
Array processing
Validation
Matplotlib and Seaborn

Used for:

Data visualization
Histograms
Boxplots
Scatterplots
Correlation heatmaps
Scikit-learn

Used for:

Train-test splitting
Feature scaling
One-hot encoding
Preprocessing pipelines
Regression models
Multi-output regression
Model evaluation
Joblib

Used for:

Saving trained models
Loading trained models
Saving preprocessing pipelines
Saving feature information

49. Important Design Decisions
Existing Target Variables

The five target variables already exist in the dataset.

They were not created during feature engineering.

Feature engineering was only used to create additional input features.

Outliers

Potential outliers were investigated using boxplots.
They were not automatically removed because health-related extreme values can represent legitimate observations.
Removing them without a strong justification could remove important high-risk cases.

Multiple Models

Instead of selecting a single algorithm immediately, five different regression approaches were experimented with.
This allows the project to compare different model behaviors.

Target-Specific Model Selection

Different targets use different best-performing models.
This is preferable to assuming that one algorithm must perform best for every health risk.

Reusable Preprocessing

The preprocessing process was saved as a reusable pipeline.
This is important because the same transformations must be applied to new users.

50. Limitations

This project has several limitations that should be recognized.

Dataset Dependency - The model's performance depends on the quality and characteristics of the dataset used for training.

Dataset-Defined Risk Scores - The model predicts the risk-score variables provided by the dataset. These scores should not automatically be interpreted as clinically validated medical risk estimates.

No Medical Diagnosis - The system is intended as a health-risk prediction and lifestyle-support project, not a diagnostic medical system.

Recommendation Quality - The quality of the future recommendation system will depend on the recommendation API and the information supplied to it.

Generalization - Good test-set performance does not guarantee that the model will perform equally well for every real-world population.

51. Future Improvements

Several improvements can be considered in future versions.

Machine Learning Improvements
Hyperparameter tuning
Cross-validation
Feature importance analysis
Model explainability
SHAP analysis
Additional regression models
Model monitoring
Better validation strategies
Recommendation Improvements
Personalized recommendation API
User preference integration
Context-aware recommendations
Recommendation history
Recommendation feedback
Recommendation ranking
Web Application Improvements
User authentication
Health dashboard
Risk visualizations
Recommendation dashboard
Prediction history
User profile
Database integration
52. Final Project Concept

The complete project can be summarized as:

A Personalized Health Recommendation System that uses machine learning to predict five health risk scores from an individual's health, lifestyle, demographic, and medical-history information, and then uses these predicted risks to provide personalized lifestyle recommendations through an API-based recommendation component.

The machine learning component has now been developed as a complete pipeline:

Data
 ↓
Cleaning
 ↓
EDA
 ↓
Feature Engineering
 ↓
Preprocessing
 ↓
Model Training
 ↓
Model Evaluation
 ↓
Model Selection
 ↓
Model Saving
 ↓
Prediction Testing

The next stage is to build the personalized recommendation component, followed by integration into a web application.

53. Final System Vision

The final system will work as follows:

                    USER
                      |
                      v
             Enter Health Data
                      |
                      v
              Backend / API
                      |
                      v
          ┌──────────────────────┐
          │   ML Prediction      │
          │      Pipeline        │
          └──────────────────────┘
                      |
                      v
             Five Risk Scores
                      |
        ┌─────────────┼─────────────┐
        |             |             |
        v             v             v
    Diabetes     Hypertension    Heart Disease
        |             |             |
        └─────────────┼─────────────┘
                      |
              Obesity / Cholesterol
                      |
                      v
          ┌──────────────────────┐
          │ Recommendation API   │
          └──────────────────────┘
                      |
                      v
       Personalized Lifestyle Advice
                      |
                      v
              Web Application
                      |
                      v
                USER RESULTS