# IndianFood AI — Full-Stack Nutrition Analyzer

IndianFood AI is a full-stack web application that helps users estimate the nutritional values of Indian foods. Users can search for food, select its preparation type, enter serving size, analyze food images, and track their daily nutrition.

This project is developed using frontend web technologies, Python FastAPI, SQLAlchemy, and SQLite.

## 1. Project Objectives

- Estimate nutritional values of Indian foods.
- Allow users to search for different food items.
- Calculate nutrition based on serving size.
- Provide optional AI-based food image recognition.
- Maintain daily meal history.
- Display daily nutrition summaries and weekly reports.

## 2. Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| API Testing | FastAPI Swagger UI |
| AI Image Recognition | OpenAI API (optional) |
| Data Processing | Python, CSV |

## 3. Main Features

### Food Analysis
- Search for Indian food items.
- Get food suggestions while typing.
- Select preparation types such as Home, Restaurant, and Dhaba.
- Enter serving quantity in grams.
- Calculate nutritional values automatically.

### Image Recognition
- Upload a food image.
- Use optional AI-based food recognition.
- Estimate the nutritional information of recognized food.

### Nutrition Information
The application displays:
- Calories
- Protein
- Carbohydrates
- Total fat
- Dietary fibre
- Sugar
- Saturated fat
- Sodium
- Calcium
- Iron
- Potassium
- Vitamin C

### Meal Tracking
- Save analyzed meals.
- View meal history.
- Delete saved meals.
- Track daily calorie and macronutrient intake.

### Dashboard and Reports
- Daily nutrition summary.
- Calorie target progress.
- Weekly calorie report.
- Macronutrient comparison.

## 4. Project Structure

```text
IndianFoodAI_FullStack/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── nutrition.py
│   │   └── seed.py
│   └── indian_food_ai.db
│
├── data/
│   ├── starter_foods.csv
│   ├── katori_indian_foods_raw.csv
│   └── SOURCES.md
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── scripts/
│   ├── import_foods.py
│   └── migrate_food_preparations.py
│
├── uploads/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── ARCHITECTURE.md
└── README.md
```

## 5. Installation and Setup

### Requirements
- Python 3.10 or above
- Visual Studio Code
- Web browser

### Step 1: Open the project

Open the project folder in Visual Studio Code.

### Step 2: Create a virtual environment

```powershell
python -m venv venv
```

### Step 3: Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Copy `.env.example` to `.env` and configure the required settings.

### Step 6: Start the application

Run this command from the project root folder:

```powershell
uvicorn app.main:app --reload --app-dir backend
```

### Step 7: Open the application

Website: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

SQLite is used by default. The database is created automatically when the backend starts.

## 6. Database

The application uses SQLite and SQLAlchemy.

Main database tables:

**Foods**
- Food ID
- Food name
- Preparation type
- Category
- Nutritional values
- Data source

**Meal Logs**
- Log ID
- Food name
- Serving size
- Calories
- Protein
- Carbohydrates
- Fat
- Date and time

The database stores food information and saved meal records.

## 7. Dataset and Data Sources

The project uses Indian food nutrition records, including the Katori Indian Food Nutrition Dataset and starter food records.

Data source documentation is available in `data/SOURCES.md`.

Important notes:
- Katori dataset values are recipe-based estimates.
- Starter food values are illustrative.
- IFCT2017 is used as a reference; this project does not claim to contain the complete official IFCT2017 dataset.
- Only authorized nutrition records should be added or redistributed.

To import a supported CSV file:

```powershell
python scripts/import_foods.py data/your_foods.csv
```

Nutritional values should be provided per 100 grams.

## 8. Nutrition Calculation

The application scales nutritional values according to the selected serving size.

**Formula:**

```text
Nutrient Amount =
(Nutrient Value per 100g × Serving Size) / 100
```

For example, if a food contains 150 kcal per 100 grams and the user selects 200 grams:

```text
(150 × 200) / 100 = 300 kcal
```

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend status |
| GET | `/api/foods` | Search food records |
| POST | `/api/analyze/text` | Analyze typed food |
| POST | `/api/analyze/image` | Analyze uploaded image |
| GET | `/api/logs` | View meal history |
| POST | `/api/logs` | Save a meal |
| DELETE | `/api/logs/{id}` | Delete a meal |
| GET | `/api/dashboard/today` | Get daily nutrition summary |

API endpoints can be tested using the Swagger interface at `/docs`.

## 10. Optional AI Image Recognition

Image recognition requires an OpenAI API key.

Configure the following variables in `.env`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4.1-mini
```

Restart the backend after changing the configuration.

**Note:** API usage may incur charges. Food search, database nutrition calculations, and meal tracking can still work without image recognition.

## 11. Accuracy and Limitations

- Nutrition values depend on the quality of the available food records.
- Food preparation methods can change nutritional values.
- Images cannot determine exact food weight or hidden ingredients.
- AI-based image recognition provides estimates, not laboratory measurements.
- This application is developed for educational purposes and is not a substitute for professional medical or dietary advice.

## 12. Future Enhancements

- Expand the Indian food nutrition dataset.
- Improve food image recognition.
- Add more detailed nutrition reports.
- Improve food search and filtering.
- Support additional food categories.

---

**Project:** IndianFood AI — Full-Stack Nutrition Analyzer  
**Developed using:** HTML, CSS, JavaScript, Python, FastAPI, SQLAlchemy and SQLite.