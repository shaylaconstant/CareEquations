# CareEquations

### Behavioral Health Decision Intelligence Platform

CareEquations is a healthcare analytics and decision-support platform designed to help behavioral health organizations understand service demand, improve operational efficiency, evaluate staffing needs, and identify appointment attendance risks.

The project combines healthcare knowledge, software development, data analytics, and machine learning to address operational challenges within behavioral health services.

## Key Features

### Executive Overview
- Interactive healthcare analytics dashboard
- Patient and appointment statistics
- Service utilization trends
- Appointment attendance analysis
- Transportation accessibility analysis

### Staffing Simulator
- Interactive workforce planning
- Staffing cost analysis
- Provider capacity evaluation
- Demand growth simulation

### Service Demand Forecast
- Historical appointment trend analysis
- Machine learning-based demand forecasting
- Future service demand projections

### Budget Analysis
- Healthcare operational cost analysis
- Financial data visualization
- Service expense evaluation

### Appointment Risk Analytics
- Predictive appointment no-show modeling
- Interactive appointment risk simulator
- Machine learning model comparison
- Feature importance analysis
- Model performance evaluation

### AI Insights
- Automated analytical insights
- Data-driven operational recommendations
- Identification of service delivery patterns

## Dataset

CareEquations uses a synthetic behavioral health dataset containing:

- 10,000 patient records
- 50,000 appointment records
- 37,382 completed appointments
- 8,005 missed appointments
- 4,613 cancelled appointments

All records are artificially generated. No real patient information or protected health information is used.

## Machine Learning

Three classification models were evaluated:

- Logistic Regression
- Random Forest
- Gradient Boosting

Gradient Boosting was selected based on validation average precision.

Patient-level data splitting was used to prevent the same patient from appearing across training, validation, and testing datasets.

### Model Performance

| Evaluation Metric | Result |
|---|---:|
| Training Records | 27,371 |
| Validation Records | 9,036 |
| Testing Records | 8,980 |
| Classification Threshold | 0.17 |
| Accuracy | 56.55% |
| Precision | 23.71% |
| Recall | 61.17% |
| F1 Score | 34.18% |
| ROC-AUC | 62.47% |
| Average Precision | 27.74% |
| Baseline Average Precision | 18.44% |

The model prioritizes identifying potentially missed appointments over maximizing overall accuracy. Its performance remains limited and requires further validation before any real-world use.

## Software Quality Assurance

The project includes 20 automated tests covering:

- Database connectivity
- Database structure
- Data integrity
- Record validation
- Referential integrity
- Machine learning functionality
- Prediction probability validation
- Model evaluation metrics

Latest local test results: 20 out of 20 tests passed.

## Technology Stack

- Python
- Streamlit
- SQLite
- SQL
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Pytest
- HTML
- CSS

## Project Structure

```text
CareEquations/
├── app.py
├── modules/
│   ├── analytics.py
│   ├── dashboard.py
│   ├── staffing.py
│   ├── forecast.py
│   ├── budget.py
│   ├── insights.py
│   ├── prediction.py
│   └── risk_dashboard.py
├── data/
├── database/
├── tests/
├── .streamlit/
├── .gitignore
├── requirements.txt
└── README.md
```

## Running the Application Locally

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

Run automated tests:

```bash
python -m pytest tests -v
```

## Future Development

- Expanded predictive modeling
- Improved model performance
- Model fairness evaluation
- Role-based access control
- Automated testing pipelines
- Cloud database integration
- Enhanced reporting capabilities

## Ethical Considerations

CareEquations is an educational and portfolio project. Its predictive models have not been clinically validated and should not be used to make clinical decisions, determine patient eligibility, or restrict access to healthcare services.

## About the Developer

Developed by Shayla Constant.

With a background in social work, behavioral health, and computer science, I created CareEquations to explore how technology can improve healthcare operations, support organizational decision-making, and address barriers to service accessibility.

This project demonstrates my interests in software engineering, healthcare technology, data analytics, machine learning, and software quality assurance.
