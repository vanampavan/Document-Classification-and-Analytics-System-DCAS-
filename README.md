# 📄 Document Classification and Analytics System (DCAS)

> **Final Year B.Tech Mini Project** | ML + NLP + Flask + MySQL

---

## 🧠 Problem Statement

In the digital age, organizations receive thousands of documents daily — reports, emails, research papers, legal notices, and more. Manually categorizing these documents is time-consuming, error-prone, and not scalable. This system automates document classification using Machine Learning and NLP, while providing powerful analytics to help organizations make data-driven decisions.

---

## 🎯 Objectives

1. Automatically classify uploaded documents into predefined categories.
2. Extract and preprocess text from PDF, DOCX, and TXT files.
3. Train and compare multiple ML algorithms (Naive Bayes, Random Forest, Logistic Regression).
4. Provide an analytics dashboard with category stats, keyword clouds, and upload trends.
5. Enable search and filter functionality for easy document retrieval.
6. Support admin and user role-based access control.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                        │
│         HTML + CSS + Bootstrap + Chart.js               │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST API
┌────────────────────▼────────────────────────────────────┐
│                   FLASK BACKEND                         │
│   Auth │ Upload │ Classify │ Analytics │ Admin API      │
└──────┬─────────────┬──────────────────┬─────────────────┘
       │             │                  │
┌──────▼──────┐ ┌────▼──────┐  ┌───────▼────────┐
│  MySQL DB   │ │ File Store│  │   ML Engine    │
│  Users,Docs │ │/uploads/  │  │ scikit-learn   │
│  Categories │ │           │  │ nltk, TF-IDF   │
└─────────────┘ └───────────┘  └────────────────┘
```

---

## 📁 Project Folder Structure

```
dcas/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models.py                # SQLAlchemy DB models
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py            # Login/Register routes
│   ├── documents/
│   │   ├── __init__.py
│   │   └── routes.py            # Upload/view routes
│   ├── analytics/
│   │   ├── __init__.py
│   │   └── routes.py            # Analytics API routes
│   └── admin/
│       ├── __init__.py
│       └── routes.py            # Admin panel routes
├── ml/
│   ├── preprocess.py            # Text preprocessing
│   ├── train_model.py           # Model training script
│   ├── classifier.py            # Prediction engine
│   └── models/                  # Saved .pkl model files
│       ├── nb_model.pkl
│       ├── rf_model.pkl
│       ├── lr_model.pkl
│       └── tfidf_vectorizer.pkl
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── uploads/                 # Uploaded documents
├── templates/
│   ├── base.html
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── dashboard/
│   │   ├── index.html
│   │   └── analytics.html
│   ├── documents/
│   │   ├── upload.html
│   │   └── list.html
│   └── admin/
│       └── panel.html
├── dataset/
│   ├── sample_documents.csv     # Training dataset
│   └── generate_dataset.py      # Dataset generator script
├── config.py                    # App configuration
├── requirements.txt             # Python dependencies
├── schema.sql                   # MySQL DB schema
├── run.py                       # App entry point
└── README.md
```

---

## 🔧 Methodology

```
Document Input
     │
     ▼
Text Extraction (PyMuPDF / python-docx / pytesseract)
     │
     ▼
Text Preprocessing (NLTK: tokenize → lowercase → remove stopwords → stem/lemmatize)
     │
     ▼
TF-IDF Vectorization
     │
     ▼
ML Classification (Naive Bayes / Random Forest / Logistic Regression)
     │
     ▼
Category + Confidence Score → Store in DB → Display to User
     │
     ▼
Analytics Dashboard (Charts, Keywords, Trends)
```

---

## ⚙️ Installation Steps

### Prerequisites
- Python 3.9+
- MySQL 8.0+
- pip

### Step 1: Clone / Extract Project
```bash
cd dcas
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
python -m nltk.downloader stopwords wordnet punkt averaged_perceptron_tagger
```

### Step 4: Setup MySQL Database
```bash
mysql -u root -p < schema.sql
```

### Step 5: Configure Environment
```bash
# Edit config.py — set your DB credentials and secret key
```

### Step 6: Train ML Models
```bash
python ml/train_model.py
```

### Step 7: Run the Application
```bash
python run.py
```
Visit: `http://localhost:5000`

**Initial administrator:** Create or configure the administrator account using your local deployment's user-management process. Do not publish default credentials. If credentials were previously committed, rotate them before deploying.

---

## 🚀 Deployment Steps

### Local Deployment
```bash
python run.py
```

> If you want to access DCAS from a phone on the same Wi-Fi network, open the browser on the phone and use the Windows machine IP address.
> For example: `http://192.168.31.78:5000`
>
> Do not use `localhost` or `127.0.0.1` on the phone — those refer to the phone itself.
>
> If the page does not load, make sure Windows Defender Firewall allows Python or port `5000`.

### Production (Gunicorn + Nginx)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

### Docker Deployment
Build and run with Docker:
```bash
docker build -t dcas .
docker run -p 5000:5000 --env-file .env.example dcas
```

Or use Docker Compose with MySQL:
```bash
docker compose up --build
```

The included `.env.example` shows the environment variables used by the container.

---

## 📊 ML Algorithms Used

| Algorithm | Strength | Use Case |
|---|---|---|
| Naive Bayes | Fast, works well with text | Baseline classifier |
| Logistic Regression | Probabilistic, interpretable | Best overall accuracy |
| Random Forest | Robust, handles noise | Ensemble classification |

---

## 🌟 Standout Features

| Feature | Description |
|---|---|
| 🤖 AI Summarizer | Auto-generates a 3-sentence summary per document |
| 🔍 Explainable AI (XAI) | Shows top keywords that drove the classification |
| 📷 OCR Support | Tesseract OCR for scanned/image PDFs |
| 🌙 Dark Mode | Full dark/light theme toggle |
| 📊 Real-time Analytics | Live charts with Chart.js |
| 🔁 Duplicate Detection | Hash-based duplicate document detection |
| 🎭 Role-based Login | Admin vs User permissions |
| 🌍 Multi-language Ready | Architecture supports language detection |

---

## 📈 Evaluation Metrics

- **Accuracy** – Overall correct predictions
- **Precision** – True positives / (True positives + False positives)
- **Recall** – True positives / (True positives + False negatives)
- **F1-Score** – Harmonic mean of Precision and Recall
- **Confusion Matrix** – Visual breakdown by category

---

## 🔮 Future Enhancements

1. **Deep Learning** – BERT/transformers for higher accuracy
2. **Voice Search** – Web Speech API integration
3. **Real-time Collaboration** – Multi-user document annotation
4. **Cloud Storage** – AWS S3 / Google Cloud Storage
5. **Mobile App** – React Native companion app
6. **Batch Processing** – Upload and classify zip archives
7. **Email Integration** – Auto-classify incoming emails
8. **API Marketplace** – Expose classification as a public API

---

## 📚 Recommended Datasets

| Dataset | Source | Categories |
|---|---|---|
| 20 Newsgroups | scikit-learn built-in | 20 news topics |
| Reuters-21578 | UCI Repository | Finance/News |
| AG News | Kaggle | 4 news categories |
| BBC News | Kaggle | 5 categories |

---

## 🎓 Conclusion

The Document Classification and Analytics System (DCAS) successfully demonstrates how Machine Learning and NLP can automate document management at scale. By combining TF-IDF vectorization with ensemble ML algorithms, the system achieves high accuracy while remaining interpretable. The analytics dashboard provides actionable insights, making DCAS a complete, deployable solution suitable for enterprises, academic institutions, and government offices.

---

## 👥 Team & Tech Stack

- **Backend**: Python 3.9, Flask 2.x, SQLAlchemy
- **Frontend**: HTML5, CSS3, Bootstrap 5, Chart.js
- **ML**: scikit-learn, NLTK, pandas, numpy
- **Database**: MySQL 8.0
- **OCR**: Tesseract + pytesseract
- **PDF**: PyMuPDF (fitz), python-docx
