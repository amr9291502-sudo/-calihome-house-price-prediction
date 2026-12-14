
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    silhouette_score
)

# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------
st.set_page_config(
    page_title="CaliHome | Housing Intelligence",
    page_icon="⌂",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Premium, restrained visual system
# ------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
  --ink:#14243A; --muted:#718096; --paper:#F4F7FB; --card:#FFFFFF;
  --blue:#2864DC; --cyan:#27B6C5; --line:#E5EBF3; --navy:#10243D;
}
html, body, [class*="css"] {font-family:'DM Sans','Manrope',sans-serif;}
.stApp {background:linear-gradient(135deg,#F5F8FC 0%,#EEF3F9 100%); color:var(--ink);}
[data-testid="stHeader"] {background:rgba(244,247,251,.82);}
.block-container {padding-top:1.5rem; padding-bottom:3rem; max-width:1500px;}
[data-testid="stSidebar"] {background:#10243D;}
[data-testid="stSidebar"] * {color:#EAF1FC !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:8px 10px; border-radius:9px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#1B385B;}
.hero {
  background:linear-gradient(115deg,#10243D 0%,#173E68 58%,#216E91 100%);
  border-radius:22px; padding:30px 34px; color:white; position:relative; overflow:hidden;
  box-shadow:0 16px 38px rgba(16,36,61,.16); margin-bottom:22px;
}
.hero:after {content:""; position:absolute; width:270px; height:270px; border:1px solid rgba(255,255,255,.13);
  border-radius:50%; right:-45px; top:-135px; box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025);}
.hero-kicker {font-size:11px; letter-spacing:2.2px; text-transform:uppercase; color:#9EDCE4; font-weight:800;}
.hero h1 {font-family:'Manrope',sans-serif; font-size:34px; line-height:1.15; margin:8px 0 9px; color:#fff;}
.hero p {color:#D3E2F2; font-size:14px; margin:0; max-width:760px;}
.section-title {font-family:'Manrope',sans-serif; font-weight:800; font-size:22px; color:#14243A; margin:18px 0 4px;}
.section-sub {color:#718096; font-size:13px; margin-bottom:16px;}
.metric-card {background:#fff; border:1px solid #E5EBF3; border-radius:16px; padding:17px 18px;
  box-shadow:0 5px 18px rgba(25,48,78,.045); min-height:112px;}
.metric-label {color:#718096; font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:1px;}
.metric-value {font-family:'Manrope',sans-serif; color:#14243A; font-weight:800; font-size:27px; margin-top:7px;}
.metric-note {font-size:11px; color:#8795A8; margin-top:2px;}
.panel {background:#fff; border:1px solid #E5EBF3; border-radius:16px; padding:18px 20px;
  box-shadow:0 5px 18px rgba(25,48,78,.04); margin-bottom:14px;}
div[data-testid="stDataFrame"] {border:1px solid #E5EBF3; border-radius:12px; overflow:hidden;}
.stButton>button {background:linear-gradient(100deg,#2864DC,#27A9B9); color:white; border:0; border-radius:10px;
  padding:10px 20px; font-weight:700; transition:all .2s ease;}
.stButton>button:hover {transform:translateY(-1px); box-shadow:0 7px 18px rgba(40,100,220,.22); color:white;}
div[data-testid="stAlert"] {border-radius:12px;}
.small-note {font-size:11px; color:#8492A6;}
hr {border-color:#E5EBF3;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

FEATURES = [
    "MedInc", "HouseAge", "AveRooms", "AveBedrms",
    "Population", "AveOccup", "Latitude", "Longitude"
]
TARGET = "MedHouseVal"
OUTLIER_COLS = ["AveRooms", "AveBedrms", "AveOccup"]
PALETTE = ["#2864DC", "#27B6C5", "#F2A65A", "#8A79D6", "#E4778A"]

# ------------------------------------------------------------
# Data + model pipeline (cached so reruns do not retrain)
# ------------------------------------------------------------
@st.cache_data(show_spinner="Loading California housing data...")
def load_data():
    frame = fetch_california_housing(as_frame=True).frame.copy()
    return frame

@st.cache_resource(show_spinner="Training the models for the first time...")
def train_all_models():
    df = load_data()
    X = df.drop(columns=[TARGET])
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    X_train = X_train.copy()
    X_test = X_test.copy()

    # Match the notebook: learn IQR limits from training data only.
    limits = {}
    for col in OUTLIER_COLS:
        q1, q3 = X_train[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        limits[col] = (float(low), float(high))
        X_train[col] = X_train[col].clip(low, high)
        X_test[col] = X_test[col].clip(low, high)

    regressors = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(random_state=42),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
        "SVR": make_pipeline(StandardScaler(), SVR(kernel="rbf")),
    }
    reg_predictions, reg_models, reg_rows = {}, {}, []
    for name, model in regressors.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        reg_models[name] = model
        reg_predictions[name] = pred
        mse = mean_squared_error(y_test, pred)
        reg_rows.append({
            "Model": name,
            "MAE": mean_absolute_error(y_test, pred),
            "MSE": mse,
            "RMSE": np.sqrt(mse),
            "R² Score": r2_score(y_test, pred),
        })
    reg_results = pd.DataFrame(reg_rows).sort_values("R² Score", ascending=False)

    # Classification target: low / medium / high using train-set quantiles.
    q1, q2 = y_train.quantile(0.33), y_train.quantile(0.66)
    labels = ["Low", "Medium", "High"]
    y_train_class = pd.cut(y_train, [-np.inf, q1, q2, np.inf], labels=labels)
    y_test_class = pd.cut(y_test, [-np.inf, q1, q2, np.inf], labels=labels)

    classifiers = {
        "Logistic Regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000)
        ),
        "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
    }
    class_models, class_rows, class_predictions = {}, [], {}
    for name, model in classifiers.items():
        model.fit(X_train, y_train_class)
        pred = model.predict(X_test)
        class_models[name] = model
        class_predictions[name] = pred
        class_rows.append({
            "Model": name,
            "Accuracy": accuracy_score(y_test_class, pred),
            "Precision": precision_score(y_test_class, pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test_class, pred, average="weighted", zero_division=0),
            "F1-Score": f1_score(y_test_class, pred, average="weighted", zero_division=0),
        })
    class_results = pd.DataFrame(class_rows).sort_values("Accuracy", ascending=False)

    # Clustering: StandardScaler + KMeans(k=2), as in the notebook.
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
    kmeans_labels = kmeans.fit_predict(X_train_scaled)
    cluster_df = X_train.copy()
    cluster_df[TARGET] = y_train.values
    cluster_df["Cluster"] = kmeans_labels
    kmeans_analysis = cluster_df.groupby("Cluster").agg(
        Number_of_Houses=(TARGET, "count"),
        Average_House_Price=(TARGET, "mean"),
        Median_House_Price=(TARGET, "median"),
        Min_House_Price=(TARGET, "min"),
        Max_House_Price=(TARGET, "max"),
    ).reset_index()

    # Agglomerative clustering uses a deterministic 3,000-row sample.
    rng = np.random.RandomState(42)
    sample_size = min(3000, len(X_train_scaled))
    sample_indices = rng.choice(len(X_train_scaled), size=sample_size, replace=False)
    sample_scaled = X_train_scaled[sample_indices]
    agg = AgglomerativeClustering(n_clusters=2, linkage="ward")
    agg_labels = agg.fit_predict(sample_scaled)
    kmeans_sample = KMeans(n_clusters=2, random_state=42, n_init=10)
    kmeans_sample_labels = kmeans_sample.fit_predict(sample_scaled)
    cluster_results = pd.DataFrame({
        "Model": ["KMeans", "Agglomerative"],
        "Silhouette Score": [
            silhouette_score(sample_scaled, kmeans_sample_labels),
            silhouette_score(sample_scaled, agg_labels),
        ],
    }).sort_values("Silhouette Score", ascending=False)

    agg_df = X_train.iloc[sample_indices].copy()
    agg_df[TARGET] = y_train.iloc[sample_indices].values
    agg_df["Cluster"] = agg_labels
    agg_analysis = agg_df.groupby("Cluster").agg(
        Number_of_Houses=(TARGET, "count"),
        Average_House_Price=(TARGET, "mean"),
        Median_House_Price=(TARGET, "median"),
        Min_House_Price=(TARGET, "min"),
        Max_House_Price=(TARGET, "max"),
    ).reset_index()

    importance = pd.DataFrame({
        "Feature": FEATURES,
        "Importance": reg_models["Random Forest"].feature_importances_,
    }).sort_values("Importance", ascending=False)

    return {
        "df": df, "X_train": X_train, "X_test": X_test,
        "y_train": y_train, "y_test": y_test,
        "limits": limits, "reg_models": reg_models,
        "reg_predictions": reg_predictions, "reg_results": reg_results,
        "class_models": class_models, "class_predictions": class_predictions,
        "class_results": class_results, "y_test_class": y_test_class,
        "q1": float(q1), "q2": float(q2), "labels": labels,
        "scaler": scaler, "kmeans": kmeans, "kmeans_analysis": kmeans_analysis,
        "cluster_results": cluster_results, "agg_analysis": agg_analysis,
        "importance": importance, "sample_scaled": sample_scaled,
        "kmeans_labels": kmeans_labels,
    }

def hero(kicker, title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">{kicker}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )

def section(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def metric(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

def money_from_target(value):
    # California Housing target is measured in units of $100,000.
    return f"${value * 100000:,.0f}"


# ------------------------------------------------------------
# Interface language support (English / Arabic)
# ------------------------------------------------------------
import re

_TRANSLATIONS = {
    "English": "الإنجليزية",
    "العربية": "العربية",
    "Language / اللغة": "اللغة",
    "Overview": "نظرة عامة",
    "Explore Data": "استكشاف البيانات",
    "Market Map": "خريطة السوق",
    "Price Prediction": "توقع أسعار العقارات",
    "Regression Lab": "معمل الانحدار",
    "Market Segments": "شرائح السوق",
    "Model Insights": "تحليل النماذج",
    "About the Project": "عن المشروع",
    "WORKSPACE": "مساحة العمل",
    "PROJECT STATUS": "حالة المشروع",
    "Data pipeline ready": "مسار البيانات جاهز",
    "7 predictive models": "7 نماذج تنبؤية",
    "2 clustering approaches": "طريقتان للتجميع",
    "California Housing · ML Analytics": "الإسكان في كاليفورنيا · تحليلات تعلم الآلة",
    "Built with Streamlit & scikit-learn": "تم التطوير باستخدام Streamlit و scikit-learn",
    "CALIFORNIA HOUSING · ANALYTICS": "الإسكان في كاليفورنيا · التحليلات",
    "A clearer view of the housing market.": "رؤية أوضح لسوق الإسكان.",
    "An interactive machine-learning workspace for exploring California housing data, estimating property values, and comparing predictive models.": "منصة تفاعلية لتعلم الآلة تستكشف بيانات الإسكان في كاليفورنيا، وتقدّر قيم العقارات، وتقارن بين النماذج التنبؤية.",
    "Properties in dataset": "العقارات في مجموعة البيانات",
    "Observations available": "سجل متاح",
    "Input variables": "المتغيرات المدخلة",
    "Property & location signals": "خصائص العقار ومؤشرات الموقع",
    "Top regression model": "أفضل نموذج انحدار",
    "Top classification model": "أفضل نموذج تصنيف",
    "Market snapshot": "لمحة عن السوق",
    "A quick look at the distribution and geography of the dataset.": "نظرة سريعة على توزيع البيانات ومواقعها الجغرافية.",
    "House value distribution": "توزيع قيم المنازل",
    "Median value (× $100,000)": "القيمة الوسيطة (× 100,000 دولار)",
    "Number of records": "عدد السجلات",
    "Where the observations are located": "التوزيع الجغرافي للسجلات",
    "What this workspace contains": "ماذا تحتوي هذه المنصة؟",
    "Explore the data": "استكشف البيانات",
    "Understand distributions, missing values, correlations, and geographic patterns.": "افهم التوزيعات والقيم المفقودة والارتباطات والأنماط الجغرافية.",
    "Estimate a home value": "قدّر قيمة منزل",
    "Use the trained Random Forest regression model to produce an instant estimate.": "استخدم نموذج الغابة العشوائية المدرّب للحصول على تقدير فوري.",
    "Compare machine learning": "قارن نماذج تعلم الآلة",
    "Review regression, classification, clustering, and feature importance results.": "راجع نتائج الانحدار والتصنيف والتجميع وأهمية الخصائص.",
    "DATA EXPLORER": "مستكشف البيانات",
    "Know the data before the model.": "افهم البيانات قبل بناء النموذج.",
    "Explore the California Housing dataset used throughout the project.": "استكشف مجموعة بيانات الإسكان في كاليفورنيا المستخدمة في المشروع.",
    "Rows": "عدد الصفوف",
    "Columns": "عدد الأعمدة",
    "Missing values": "القيم المفقودة",
    "Duplicate rows": "الصفوف المكررة",
    "Dataset preview": "معاينة مجموعة البيانات",
    "Feature distributions": "توزيعات الخصائص",
    "Choose a variable": "اختر متغيرًا",
    "Correlation map": "خريطة الارتباط",
    "Geographic value map": "الخريطة الجغرافية للقيم",
    "CALIFORNIA HOUSING · GEOGRAPHY": "الإسكان في كاليفورنيا · الجغرافيا",
    "Explore California's housing landscape.": "استكشف خريطة الإسكان في كاليفورنيا.",
    "Browse the locations of the dataset observations and see how median house values vary across the state.": "تصفح مواقع السجلات في مجموعة البيانات وشاهد اختلاف القيم الوسيطة للمنازل في أنحاء الولاية.",
    "Map filters": "إعدادات تصفية الخريطة",
    "Narrow the observations by median house value and choose how many locations to display.": "حدد نطاق قيم المنازل الوسيطة واختر عدد المواقع التي تريد عرضها.",
    "Median house value range (× $100,000)": "نطاق القيمة الوسيطة للمنزل (× 100,000 دولار)",
    "The dataset target is measured in units of $100,000.": "القيمة المستهدفة في مجموعة البيانات مقاسة بوحدات 100,000 دولار.",
    "Maximum locations on the map": "الحد الأقصى للمواقع على الخريطة",
    "No observations fall within this value range. Widen the slider to show locations.": "لا توجد سجلات ضمن نطاق القيم المحدد. وسّع النطاق لعرض المواقع.",
    "Matching observations": "السجلات المطابقة",
    "Records inside the selected range": "السجلات ضمن النطاق المحدد",
    "Locations displayed": "المواقع المعروضة",
    "Sample shown on the map": "عينة ظاهرة على الخريطة",
    "Average house value": "متوسط قيمة المنزل",
    "Average of matching records": "متوسط السجلات المطابقة",
    "Median value (× $100,000)": "القيمة الوسيطة (× 100,000 دولار)",
    "Median income": "الدخل الوسيط",
    "House age": "عمر المنزل",
    "Average rooms": "متوسط عدد الغرف",
    "California housing observations": "سجلات الإسكان في كاليفورنيا",
    "Value<br>(× $100k)": "القيمة<br>(× 100 ألف دولار)",
    "Each marker represents a California census block group in the original dataset. The map displays a reproducible sample when the filtered dataset contains more locations than the selected limit. Values are historical dataset targets, not live listings.": "تمثل كل علامة مجموعة سكنية إحصائية في كاليفورنيا ضمن مجموعة البيانات الأصلية. عند زيادة المواقع عن الحد المحدد، تعرض الخريطة عينة ثابتة قابلة لإعادة التكرار. القيم تاريخية ومن مجموعة البيانات وليست عروضًا عقارية مباشرة.",
    "PREDICTION STUDIO": "استوديو التوقعات",
    "Estimate a property's market value.": "قدّر القيمة السوقية للعقار.",
    "Adjust the property and neighborhood characteristics, then generate an estimate using the project's trained Random Forest model.": "عدّل خصائص العقار والمنطقة المحيطة، ثم احصل على تقدير باستخدام نموذج الغابة العشوائية المدرّب في المشروع.",
    "Property characteristics": "خصائص العقار",
    "Values are initialized to dataset medians. Change any input to explore a different scenario.": "تم ضبط القيم مبدئيًا على وسيط مجموعة البيانات. غيّر أي قيمة لتجربة سيناريو مختلف.",
    "Median income in the block group (in tens of thousands of USD).": "متوسط الدخل في المنطقة السكنية (بعشرات آلاف الدولارات).",
    "Median house age in years.": "العمر الوسيط للمنازل بالسنوات.",
    "Average number of rooms per household.": "متوسط عدد الغرف لكل أسرة.",
    "Average number of bedrooms per household.": "متوسط عدد غرف النوم لكل أسرة.",
    "Block-group population.": "عدد السكان في المنطقة السكنية.",
    "Average household occupancy.": "متوسط عدد الأفراد في الأسرة.",
    "Geographic latitude.": "خط العرض الجغرافي.",
    "Geographic longitude.": "خط الطول الجغرافي.",
    "Calculate estimated value": "احسب القيمة التقديرية",
    "Estimated median house value": "القيمة الوسيطة التقديرية للمنزل",
    "Model output: ": "ناتج النموذج: ",
    "This is a model estimate based on historical dataset patterns, not a formal appraisal or a live property quote.": "هذا تقدير ناتج عن نموذج يعتمد على أنماط بيانات تاريخية، وليس تقييمًا رسميًا أو سعرًا مباشرًا لعقار معروض للبيع.",
    "Note: the dataset target is expressed in units of $100,000. The displayed dollar amount converts that unit.": "ملاحظة: القيمة المستهدفة في مجموعة البيانات بوحدات 100,000 دولار، ويحوّل المبلغ المعروض هذه الوحدة إلى دولارات.",
    "MODEL BENCHMARK": "مقارنة النماذج",
    "Which model predicts better?": "أي نموذج يقدم تنبؤات أفضل؟",
    "Compare four regression algorithms using the same held-out test set and evaluation metrics.": "قارن بين أربع خوارزميات انحدار باستخدام مجموعة الاختبار نفسها ومقاييس التقييم نفسها.",
    "Best R²": "أفضل معامل تحديد R²",
    "Lowest MAE": "أقل متوسط خطأ مطلق",
    "Lower is better": "القيمة الأقل أفضل",
    "Lowest RMSE": "أقل جذر لمتوسط مربع الخطأ",
    "Performance comparison": "مقارنة الأداء",
    "Metric to visualize": "مقياس الأداء المراد عرضه",
    "Inspect predictions from": "افحص تنبؤات النموذج",
    ": actual vs predicted (first 250 test records)": ": القيم الفعلية مقابل المتوقعة (أول 250 سجلًا من الاختبار)",
    "Ideal prediction": "التنبؤ المثالي",
    "R² closer to 1 is better. MAE, MSE, and RMSE are error measures; lower values are better.": "كلما اقترب R² من 1 كان أفضل. أما MAE وMSE وRMSE فهي مقاييس للخطأ، والقيم الأقل أفضل.",
    "UNSUPERVISED LEARNING": "التعلم غير الخاضع للإشراف",
    "Discover groups in the housing data.": "اكتشف المجموعات داخل بيانات الإسكان.",
    "Compare KMeans and Agglomerative clustering, then inspect how the resulting groups differ in house values.": "قارن بين التجميع باستخدام KMeans والتجميع الهرمي، ثم افحص اختلاف قيم المنازل بين المجموعات الناتجة.",
    "KMeans silhouette": "معامل Silhouette لـ KMeans",
    "Agglomerative silhouette": "معامل Silhouette للتجميع الهرمي",
    "Higher generally indicates clearer separation": "القيمة الأعلى تشير عادةً إلى فصل أوضح بين المجموعات",
    "Computed on a fixed 3,000-row sample": "تم حسابه على عينة ثابتة من 3,000 صف",
    "Clustering quality": "جودة التجميع",
    "Cluster summary": "ملخص المجموعات",
    "KMeans": "خوارزمية KMeans",
    "Agglomerative": "التجميع الهرمي",
    "KMeans: average target value by cluster": "KMeans: متوسط القيمة المستهدفة لكل مجموعة",
    "The clustering models use standardized input features. Agglomerative clustering is evaluated on the same reproducible sample used in the project.": "تستخدم نماذج التجميع خصائص مدخلة موحّدة القياس. وتم تقييم التجميع الهرمي على العينة القابلة لإعادة التكرار نفسها المستخدمة في المشروع.",
    "MODEL EXPLAINABILITY": "قابلية تفسير النماذج",
    "See what drives the estimate.": "اكتشف العوامل المؤثرة في التقدير.",
    "Review the Random Forest feature-importance ranking and the classification model benchmark.": "راجع ترتيب أهمية الخصائص في نموذج الغابة العشوائية وقارن أداء نماذج التصنيف.",
    "What matters most to the regression model?": "ما أكثر العوامل تأثيرًا في نموذج الانحدار؟",
    "Feature importance describes how much a feature contributes to splits in this Random Forest model. It does not prove causation.": "توضح أهمية الخاصية مدى مساهمتها في قرارات التقسيم داخل نموذج الغابة العشوائية، لكنها لا تثبت وجود علاقة سببية.",
    "Classification benchmark": "مقارنة نماذج التصنيف",
    "The target is divided into Low, Medium, and High groups using the training-set 33rd and 66th percentiles.": "تم تقسيم القيمة المستهدفة إلى فئات منخفضة ومتوسطة ومرتفعة باستخدام المئينين 33 و66 من بيانات التدريب.",
    "Classification metric": "مقياس التصنيف",
    "PROJECT NOTES": "ملاحظات المشروع",
    "From notebook to an interactive product.": "من دفتر التجارب إلى تطبيق تفاعلي.",
    "A production-style Streamlit interface built around the workflow in the supplied California Housing notebook.": "واجهة تفاعلية باستخدام Streamlit مبنية حول خطوات العمل في دفتر مشروع الإسكان في كاليفورنيا.",
    "Project workflow": "مراحل تنفيذ المشروع",
    "01 · Data understanding": "01 · فهم البيانات",
    "Load the California Housing dataset, inspect its structure, summary statistics, duplicates, and missing values.": "تحميل مجموعة بيانات الإسكان في كاليفورنيا وفحص بنيتها والإحصاءات الوصفية والتكرارات والقيم المفقودة.",
    "02 · Preprocessing": "02 · المعالجة المسبقة",
    "Split the data, then cap selected outliers with IQR limits calculated only from the training set.": "تقسيم البيانات ثم معالجة القيم المتطرفة المختارة باستخدام حدود IQR المحسوبة من بيانات التدريب فقط.",
    "03 · Regression": "03 · الانحدار",
    "Train Linear Regression, Decision Tree, Random Forest, and an SVR pipeline with feature scaling.": "تدريب نماذج الانحدار الخطي وشجرة القرار والغابة العشوائية ونموذج SVR مع توحيد قياس الخصائص.",
    "04 · Classification": "04 · التصنيف",
    "Create Low / Medium / High target groups and compare Logistic Regression, KNN, and Random Forest.": "إنشاء فئات منخفضة ومتوسطة ومرتفعة للقيمة المستهدفة ومقارنة الانحدار اللوجستي وKNN والغابة العشوائية.",
    "05 · Clustering": "05 · التجميع",
    "Standardize the features and compare KMeans with Agglomerative clustering.": "توحيد قياس الخصائص ومقارنة KMeans بالتجميع الهرمي.",
    "06 · Model interpretation": "06 · تفسير النموذج",
    "Rank Random Forest feature importance and expose the results through interactive charts.": "ترتيب أهمية الخصائص في الغابة العشوائية وعرض النتائج من خلال رسوم بيانية تفاعلية.",
    "Important interpretation notes": "ملاحظات مهمة لتفسير النتائج",
    "The target column MedHouseVal is measured in units of $100,000. The prediction screen converts the model output into a dollar-formatted estimate.": "يُقاس العمود المستهدف MedHouseVal بوحدات 100,000 دولار. وتحول شاشة التوقع ناتج النموذج إلى قيمة معروضة بالدولار.",
    "This is an educational machine-learning project. Its estimates are based on an older public dataset and should not be used as current real-estate valuations.": "هذا مشروع تعليمي لتعلم الآلة. وتعتمد تقديراته على مجموعة بيانات عامة قديمة، لذلك لا ينبغي استخدامها كتقييمات عقارية حالية.",
    "**Data source:** California Housing dataset distributed through scikit-learn.  \n**Core stack:** Python · pandas · NumPy · scikit-learn · Plotly · Streamlit.": "**مصدر البيانات:** مجموعة بيانات California Housing المتاحة عبر scikit-learn.  \n**التقنيات الأساسية:** Python · pandas · NumPy · scikit-learn · Plotly · Streamlit.",
    "Download regression results (CSV)": "تنزيل نتائج الانحدار (CSV)",
    "Download classification results (CSV)": "تنزيل نتائج التصنيف (CSV)",
    "CaliHome Analytics · Educational machine-learning project · California Housing dataset": "CaliHome Analytics · مشروع تعليمي لتعلم الآلة · مجموعة بيانات الإسكان في كاليفورنيا",
    "Linear Regression": "الانحدار الخطي",
    "Decision Tree": "شجرة القرار",
    "Random Forest": "الغابة العشوائية",
    "Logistic Regression": "الانحدار اللوجستي",
    "Silhouette Score": "معامل Silhouette",
    "Average_House_Price": "متوسط سعر المنزل",
    "Median_House_Price": "السعر الوسيط للمنزل",
    "Min_House_Price": "أقل سعر للمنزل",
    "Max_House_Price": "أعلى سعر للمنزل",
    "Number_of_Houses": "عدد المنازل",
    "Cluster": "المجموعة",
    "Feature": "الخاصية",
    "Importance": "الأهمية",
    "Model": "النموذج",
    "Accuracy": "الدقة",
    "Precision": "الإحكام",
    "Recall": "الاستدعاء",
    "F1-Score": "مقياس F1",
    "R² Score": "معامل التحديد R²",
    "MAE": "متوسط الخطأ المطلق MAE",
    "MSE": "متوسط مربع الخطأ MSE",
    "RMSE": "جذر متوسط مربع الخطأ RMSE",
    "Actual": "القيمة الفعلية",
    "Predicted": "القيمة المتوقعة",
    "MedInc": "الدخل الوسيط",
    "HouseAge": "عمر المنزل",
    "AveRooms": "متوسط عدد الغرف",
    "AveBedrms": "متوسط عدد غرف النوم",
    "Population": "عدد السكان",
    "AveOccup": "متوسط الإشغال",
    "Latitude": "خط العرض",
    "Longitude": "خط الطول",
    "MedHouseVal": "القيمة الوسيطة للمنازل",
    "Low": "منخفض",
    "Medium": "متوسط",
    "High": "مرتفع",
    "Value": "القيمة",
    "Rows": "الصفوف",
    "Columns": "الأعمدة",
}

def _tr_fragment(fragment):
    result = fragment
    for english in sorted(_TRANSLATIONS, key=len, reverse=True):
        arabic = _TRANSLATIONS[english]
        pattern = r"(?<![A-Za-z0-9_])" + re.escape(english) + r"(?![A-Za-z0-9_])"
        result = re.sub(pattern, arabic, result, flags=re.IGNORECASE)
    return result

def _tr_text(value):
    if not IS_ARABIC or not isinstance(value, str):
        return value
    # Preserve HTML tags and attributes (for example CSS class names); translate
    # only the visible text between tags.
    if "<" in value and ">" in value:
        parts = re.split(r"(<[^>]+>)", value)
        return "".join(
            part if part.startswith("<") and part.endswith(">") else _tr_fragment(part)
            for part in parts
        )
    return _tr_fragment(value)

def _translated_frame(frame):
    translated = frame.copy()
    translated.columns = [_tr_text(str(col)) for col in translated.columns]
    for column in translated.columns:
        if pd.api.types.is_object_dtype(translated[column]) or pd.api.types.is_string_dtype(translated[column]):
            translated[column] = translated[column].map(
                lambda item: _tr_text(item) if isinstance(item, str) else item
            )
    return translated

def _install_arabic_wrappers():
    if not IS_ARABIC:
        return

    for method_name in (
        "markdown", "caption", "info", "warning", "error", "success",
        "button", "download_button", "slider", "number_input"
    ):
        original_method = getattr(st, method_name)
        def make_text_wrapper(original):
            def wrapped(text, *args, **kwargs):
                text = _tr_text(text)
                if isinstance(kwargs.get("help"), str):
                    kwargs["help"] = _tr_text(kwargs["help"])
                return original(text, *args, **kwargs)
            return wrapped
        setattr(st, method_name, make_text_wrapper(original_method))

    for method_name in ("radio", "selectbox", "segmented_control"):
        original_method = getattr(st, method_name)
        def make_choice_wrapper(original):
            def wrapped(label, options, *args, **kwargs):
                original_options = list(options)
                display_options = [_tr_text(str(option)) for option in original_options]
                selected = original(_tr_text(label), display_options, *args, **kwargs)
                try:
                    return original_options[display_options.index(selected)]
                except ValueError:
                    return selected
            return wrapped
        setattr(st, method_name, make_choice_wrapper(original_method))

    original_dataframe = st.dataframe
    def translated_dataframe(data, *args, **kwargs):
        if isinstance(data, pd.DataFrame):
            data = _translated_frame(data)
        elif hasattr(data, "data") and isinstance(data.data, pd.DataFrame):
            data.data = _translated_frame(data.data)
        return original_dataframe(data, *args, **kwargs)
    st.dataframe = translated_dataframe

    def _translate_plot_value(value):
        if isinstance(value, str):
            return _tr_text(value)
        if isinstance(value, (list, tuple, np.ndarray, pd.Series)):
            return [_translate_plot_value(item) for item in value]
        return value

    original_plotly_chart = st.plotly_chart
    def translated_plotly_chart(figure, *args, **kwargs):
        try:
            if getattr(figure.layout, "title", None) and isinstance(figure.layout.title.text, str):
                figure.layout.title.text = _tr_text(figure.layout.title.text)
            for axis_name in ("xaxis", "yaxis", "xaxis2", "yaxis2"):
                axis = getattr(figure.layout, axis_name, None)
                if axis:
                    if axis.title and isinstance(axis.title.text, str):
                        axis.title.text = _tr_text(axis.title.text)
                    if axis.ticktext is not None:
                        axis.ticktext = _translate_plot_value(axis.ticktext)
            if figure.layout.legend and figure.layout.legend.title:
                if isinstance(figure.layout.legend.title.text, str):
                    figure.layout.legend.title.text = _tr_text(figure.layout.legend.title.text)
            if figure.layout.coloraxis and figure.layout.coloraxis.colorbar:
                colorbar = figure.layout.coloraxis.colorbar
                if colorbar.title and isinstance(colorbar.title.text, str):
                    colorbar.title.text = _tr_text(colorbar.title.text)
                if colorbar.ticktext is not None:
                    colorbar.ticktext = _translate_plot_value(colorbar.ticktext)
            for annotation in figure.layout.annotations or []:
                if isinstance(annotation.text, str):
                    annotation.text = _tr_text(annotation.text)
            for trace in figure.data:
                if isinstance(getattr(trace, "name", None), str):
                    trace.name = _tr_text(trace.name)
                if isinstance(getattr(trace, "hovertemplate", None), str):
                    trace.hovertemplate = _tr_text(trace.hovertemplate)
                for attribute in ("x", "y", "text", "hovertext"):
                    value = getattr(trace, attribute, None)
                    if value is not None:
                        setattr(trace, attribute, _translate_plot_value(value))
        except Exception:
            pass
        return original_plotly_chart(figure, *args, **kwargs)
    st.plotly_chart = translated_plotly_chart

# Sidebar language selector is intentionally displayed before installing wrappers.
IS_ARABIC = False
with st.sidebar:
    _language_choice = st.selectbox(
        "Language / اللغة",
        ["English", "العربية"],
        index=0,
        key="calihome_language",
    )
    IS_ARABIC = _language_choice == "العربية"
    if IS_ARABIC:
        st.markdown(
            """
            <style>
            .stApp, .main .block-container { direction: rtl; }
            .main .block-container, .main .block-container .stMarkdown,
            .main .block-container label, .main .block-container .stCaption,
            [data-testid="stSidebar"] { text-align: right; direction: rtl; }
            [data-testid="stSidebar"] [data-testid="stRadio"] label {
                direction: rtl; flex-direction: row-reverse; text-align: right;
            }
            [data-testid="stSidebar"] [data-testid="stSelectbox"] label,
            [data-testid="stSidebar"] [data-testid="stRadio"] > label {
                text-align: right; direction: rtl;
            }
            .hero, .section-title, .section-sub, .metric-card,
            .metric-label, .metric-value, .metric-note, .panel {
                direction: rtl; text-align: right;
            }
            div[data-testid="stDataFrame"] { direction: rtl; }
            </style>
            """,
            unsafe_allow_html=True,
        )
    _install_arabic_wrappers()


# ------------------------------------------------------------
# Sidebar navigation
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⌂ CaliHome")
    st.caption("HOUSING INTELLIGENCE PLATFORM")
    st.markdown("---")
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Explore Data", "Market Map", "Price Prediction", "Regression Lab",
         "Market Segments", "Model Insights", "About the Project"],
        label_visibility="visible",
    )
    st.markdown("---")
    st.markdown("**PROJECT STATUS**")
    st.markdown("🟢 Data pipeline ready")
    st.markdown("🟢 7 predictive models")
    st.markdown("🟢 2 clustering approaches")
    st.markdown("---")
    st.caption("California Housing · ML Analytics")
    st.caption("Built with Streamlit & scikit-learn")

try:
    bundle = train_all_models()
except Exception as exc:
    st.error("The dataset could not be loaded or the models could not be prepared.")
    st.exception(exc)
    st.info("The first run may need an internet connection to download the California Housing dataset.")
    st.stop()

df = bundle["df"]
reg_results = bundle["reg_results"]
class_results = bundle["class_results"]

# ------------------------------------------------------------
# Pages
# ------------------------------------------------------------
if page == "Overview":
    hero("CALIFORNIA HOUSING · ANALYTICS", "A clearer view of the housing market.",
         "An interactive machine-learning workspace for exploring California housing data, estimating property values, and comparing predictive models.")
    st.markdown("")
    best_reg = reg_results.iloc[0]
    best_cls = class_results.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric("Properties in dataset", f"{len(df):,}", "Observations available")
    with c2: metric("Input variables", f"{len(FEATURES)}", "Property & location signals")
    with c3: metric("Top regression model", best_reg["Model"], f"R² {best_reg['R² Score']:.3f}")
    with c4: metric("Top classification model", best_cls["Model"], f"Accuracy {best_cls['Accuracy']:.1%}")
    section("Market snapshot", "A quick look at the distribution and geography of the dataset.")
    left, right = st.columns([1, 1.35])
    with left:
        fig = px.histogram(df, x=TARGET, nbins=45, title="House value distribution",
                           color_discrete_sequence=[PALETTE[0]])
        fig.update_layout(template="plotly_white", height=340, xaxis_title="Median value (× $100,000)",
                          yaxis_title="Number of records", margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        sample = df.sample(min(5000, len(df)), random_state=42)
        fig = px.scatter(sample, x="Longitude", y="Latitude", color=TARGET,
                         color_continuous_scale="Viridis", opacity=.65,
                         title="Where the observations are located",
                         hover_data=["MedInc", "HouseAge"])
        fig.update_layout(template="plotly_white", height=340, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    section("What this workspace contains")
    cards = st.columns(3)
    items = [
        ("01", "Explore the data", "Understand distributions, missing values, correlations, and geographic patterns."),
        ("02", "Estimate a home value", "Use the trained Random Forest regression model to produce an instant estimate."),
        ("03", "Compare machine learning", "Review regression, classification, clustering, and feature importance results."),
    ]
    for col, (num, title, desc) in zip(cards, items):
        with col:
            st.markdown(f'<div class="panel"><div class="hero-kicker" style="color:#27A9B9">{num}</div>'
                        f'<h3 style="margin:8px 0;color:#14243A">{title}</h3>'
                        f'<p style="font-size:13px;color:#718096">{desc}</p></div>', unsafe_allow_html=True)

elif page == "Explore Data":
    hero("DATA EXPLORER", "Know the data before the model.",
         "Explore the California Housing dataset used throughout the project.")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric("Rows", f"{df.shape[0]:,}")
    with c2: metric("Columns", str(df.shape[1]))
    with c3: metric("Missing values", f"{int(df.isna().sum().sum()):,}")
    with c4: metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")
    section("Dataset preview")
    st.dataframe(df.head(15), use_container_width=True, hide_index=True)
    section("Feature distributions")
    chosen = st.selectbox("Choose a variable", FEATURES + [TARGET], index=0)
    fig = px.histogram(df, x=chosen, nbins=50, marginal="box",
                       color_discrete_sequence=[PALETTE[1]])
    fig.update_layout(template="plotly_white", height=390, margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)
    section("Correlation map")
    corr = df.corr(numeric_only=True)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, aspect="auto")
    fig.update_layout(height=550, template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)
    section("Geographic value map")
    sample = df.sample(min(6000, len(df)), random_state=42)
    fig = px.scatter(sample, x="Longitude", y="Latitude", color=TARGET,
                     color_continuous_scale="Turbo", opacity=.65,
                     hover_data=["MedInc", "HouseAge", "AveRooms"])
    fig.update_layout(template="plotly_white", height=520)
    st.plotly_chart(fig, use_container_width=True)

elif page == "Market Map":
    hero("CALIFORNIA HOUSING · GEOGRAPHY", "Explore California's housing landscape.",
         "Browse the locations of the dataset observations and see how median house values vary across the state.")

    section("Map filters", "Narrow the observations by median house value and choose how many locations to display.")
    filter_col, sample_col = st.columns([1.35, 1])
    price_min = float(df[TARGET].min())
    price_max = float(df[TARGET].max())

    with filter_col:
        price_range = st.slider(
            "Median house value range (× $100,000)",
            min_value=price_min,
            max_value=price_max,
            value=(price_min, price_max),
            step=0.1,
            help="The dataset target is measured in units of $100,000."
        )

    with sample_col:
        point_limit = st.slider(
            "Maximum locations on the map",
            min_value=1000,
            max_value=8000,
            value=4000,
            step=500,
        )

    map_data = df.loc[df[TARGET].between(price_range[0], price_range[1])].copy()
    if map_data.empty:
        st.info("No observations fall within this value range. Widen the slider to show locations.")
    else:
        visible_points = map_data.sample(
            n=min(point_limit, len(map_data)),
            random_state=42
        ) if len(map_data) > point_limit else map_data

        k1, k2, k3 = st.columns(3)
        with k1:
            metric("Matching observations", f"{len(map_data):,}", "Records inside the selected range")
        with k2:
            metric("Locations displayed", f"{len(visible_points):,}", "Sample shown on the map")
        with k3:
            metric("Average house value", money_from_target(float(map_data[TARGET].mean())),
                   "Average of matching records")

        fig = px.scatter_map(
            visible_points,
            lat="Latitude",
            lon="Longitude",
            color=TARGET,
            color_continuous_scale=["#EAF3FF", "#B3D3FA", "#5A9AE8", "#245FA6", "#153657"],
            opacity=0.72,
            zoom=3.4,
            center={"lat": 37.2, "lon": -119.7},
            map_style="open-street-map",
            hover_data={
                "Latitude": ":.3f",
                "Longitude": ":.3f",
                TARGET: ":.2f",
                "MedInc": ":.2f",
                "HouseAge": True,
                "AveRooms": ":.1f",
            },
            labels={
                TARGET: "Median value (× $100,000)",
                "Latitude": "Latitude",
                "Longitude": "Longitude",
                "MedInc": "Median income",
                "HouseAge": "House age",
                "AveRooms": "Average rooms",
            },
            title="California housing observations",
            height=620,
        )
        fig.update_layout(
            template="plotly_white",
            margin=dict(l=8, r=8, t=54, b=8),
            coloraxis_colorbar=dict(title="Value<br>(× $100k)"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

        st.caption(
            "Each marker represents a California census block group in the original dataset. "
            "The map displays a reproducible sample when the filtered dataset contains more "
            "locations than the selected limit. Values are historical dataset targets, not live listings."
        )

elif page == "Price Prediction":
    hero("PREDICTION STUDIO", "Estimate a property's market value.",
         "Adjust the property and neighborhood characteristics, then generate an estimate using the project's trained Random Forest model.")
    model = bundle["reg_models"]["Random Forest"]
    defaults = df[FEATURES].median()
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("### Property characteristics")
    st.caption("Values are initialized to dataset medians. Change any input to explore a different scenario.")
    values = {}
    descriptions = {
        "MedInc": "Median income in the block group (in tens of thousands of USD).",
        "HouseAge": "Median house age in years.",
        "AveRooms": "Average number of rooms per household.",
        "AveBedrms": "Average number of bedrooms per household.",
        "Population": "Block-group population.",
        "AveOccup": "Average household occupancy.",
        "Latitude": "Geographic latitude.",
        "Longitude": "Geographic longitude.",
    }
    cols = st.columns(2)
    for i, feature in enumerate(FEATURES):
        low = float(df[feature].quantile(.01))
        high = float(df[feature].quantile(.99))
        default = float(np.clip(defaults[feature], low, high))
        with cols[i % 2]:
            values[feature] = st.number_input(
                feature, min_value=low, max_value=high, value=default,
                help=descriptions[feature], format="%.4f"
            )
    st.markdown('</div>', unsafe_allow_html=True)
    if st.button("Calculate estimated value", use_container_width=False):
        row = pd.DataFrame([values], columns=FEATURES)
        for col, (low, high) in bundle["limits"].items():
            row[col] = row[col].clip(low, high)
        prediction = float(model.predict(row)[0])
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("#### Estimated median house value")
        st.markdown(f'<div style="font-family:Manrope;font-size:42px;font-weight:800;color:#2864DC">{money_from_target(prediction)}</div>',
                    unsafe_allow_html=True)
        st.caption(f"Model output: {prediction:.4f} × $100,000")
        st.progress(float(np.clip(prediction / 5.0, 0, 1)))
        st.info("This is a model estimate based on historical dataset patterns, not a formal appraisal or a live property quote.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.caption("Note: the dataset target is expressed in units of $100,000. The displayed dollar amount converts that unit.")

elif page == "Regression Lab":
    hero("MODEL BENCHMARK", "Which model predicts better?",
         "Compare four regression algorithms using the same held-out test set and evaluation metrics.")
    display = reg_results.copy()
    best = display.iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: metric("Best R²", f"{best['R² Score']:.4f}", best["Model"])
    with c2: metric("Lowest MAE", f"{display['MAE'].min():.4f}", "Lower is better")
    with c3: metric("Lowest RMSE", f"{display['RMSE'].min():.4f}", "Lower is better")
    section("Performance comparison")
    st.dataframe(display.style.format({"MAE":"{:.4f}","MSE":"{:.4f}","RMSE":"{:.4f}","R² Score":"{:.4f}"}),
                 use_container_width=True, hide_index=True)
    metric_name = st.selectbox("Metric to visualize", ["R² Score", "MAE", "RMSE", "MSE"])
    ascending = metric_name != "R² Score"
    chart_df = display.sort_values(metric_name, ascending=ascending)
    fig = px.bar(chart_df, x="Model", y=metric_name, color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".3f")
    fig.update_layout(template="plotly_white", showlegend=False, height=390,
                      margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)
    selected = st.selectbox("Inspect predictions from", list(bundle["reg_models"].keys()))
    preds = bundle["reg_predictions"][selected]
    comparison = pd.DataFrame({"Actual": bundle["y_test"].values[:250],
                               "Predicted": preds[:250]})
    fig = px.scatter(comparison, x="Actual", y="Predicted",
                     title=f"{selected}: actual vs predicted (first 250 test records)",
                     opacity=.6, color_discrete_sequence=[PALETTE[0]])
    minv = min(comparison.min())
    maxv = max(comparison.max())
    fig.add_trace(go.Scatter(x=[minv,maxv], y=[minv,maxv], mode="lines",
                             name="Ideal prediction", line=dict(dash="dash", color="#E4778A")))
    fig.update_layout(template="plotly_white", height=430)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("R² closer to 1 is better. MAE, MSE, and RMSE are error measures; lower values are better.")

elif page == "Market Segments":
    hero("UNSUPERVISED LEARNING", "Discover groups in the housing data.",
         "Compare KMeans and Agglomerative clustering, then inspect how the resulting groups differ in house values.")
    results = bundle["cluster_results"]
    c1,c2 = st.columns(2)
    with c1: metric("KMeans silhouette", f"{results.loc[results['Model']=='KMeans','Silhouette Score'].iloc[0]:.4f}", "Higher generally indicates clearer separation")
    with c2: metric("Agglomerative silhouette", f"{results.loc[results['Model']=='Agglomerative','Silhouette Score'].iloc[0]:.4f}", "Computed on a fixed 3,000-row sample")
    section("Clustering quality")
    fig = px.bar(results, x="Model", y="Silhouette Score", color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".4f")
    fig.update_layout(template="plotly_white", showlegend=False, height=350)
    st.plotly_chart(fig, use_container_width=True)
    method = st.radio("Cluster summary", ["KMeans", "Agglomerative"], horizontal=True)
    summary = bundle["kmeans_analysis"] if method == "KMeans" else bundle["agg_analysis"]
    st.dataframe(summary.style.format({
        "Average_House_Price":"{:.3f}", "Median_House_Price":"{:.3f}",
        "Min_House_Price":"{:.3f}", "Max_House_Price":"{:.3f}"
    }), use_container_width=True, hide_index=True)
    fig = px.bar(summary, x="Cluster", y="Average_House_Price",
                 color="Cluster", color_discrete_sequence=PALETTE,
                 title=f"{method}: average target value by cluster", text_auto=".3f")
    fig.update_layout(template="plotly_white", showlegend=False, height=370)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The clustering models use standardized input features. Agglomerative clustering is evaluated on the same reproducible sample used in the project.")

elif page == "Model Insights":
    hero("MODEL EXPLAINABILITY", "See what drives the estimate.",
         "Review the Random Forest feature-importance ranking and the classification model benchmark.")
    importance = bundle["importance"]
    section("What matters most to the regression model?")
    fig = px.bar(importance.sort_values("Importance"), x="Importance", y="Feature",
                 orientation="h", color="Importance", color_continuous_scale="Blues",
                 text_auto=".3f")
    fig.update_layout(template="plotly_white", height=420, coloraxis_showscale=False,
                      margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Feature importance describes how much a feature contributes to splits in this Random Forest model. It does not prove causation.")
    section("Classification benchmark", "The target is divided into Low, Medium, and High groups using the training-set 33rd and 66th percentiles.")
    st.dataframe(class_results.style.format({
        "Accuracy":"{:.4f}", "Precision":"{:.4f}", "Recall":"{:.4f}", "F1-Score":"{:.4f}"
    }), use_container_width=True, hide_index=True)
    metric_pick = st.selectbox("Classification metric", ["Accuracy","Precision","Recall","F1-Score"])
    fig = px.bar(class_results.sort_values(metric_pick, ascending=False),
                 x="Model", y=metric_pick, color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".3f")
    fig.update_layout(template="plotly_white", showlegend=False, height=350)
    st.plotly_chart(fig, use_container_width=True)

else:
    hero("PROJECT NOTES", "From notebook to an interactive product.",
         "A production-style Streamlit interface built around the workflow in the supplied California Housing notebook.")
    section("Project workflow")
    workflow = [
        ("01 · Data understanding", "Load the California Housing dataset, inspect its structure, summary statistics, duplicates, and missing values."),
        ("02 · Preprocessing", "Split the data, then cap selected outliers with IQR limits calculated only from the training set."),
        ("03 · Regression", "Train Linear Regression, Decision Tree, Random Forest, and an SVR pipeline with feature scaling."),
        ("04 · Classification", "Create Low / Medium / High target groups and compare Logistic Regression, KNN, and Random Forest."),
        ("05 · Clustering", "Standardize the features and compare KMeans with Agglomerative clustering."),
        ("06 · Model interpretation", "Rank Random Forest feature importance and expose the results through interactive charts."),
    ]
    for title, desc in workflow:
        st.markdown(f'<div class="panel"><b style="color:#2864DC">{title}</b><p style="margin:6px 0 0;color:#718096;font-size:13px">{desc}</p></div>',
                    unsafe_allow_html=True)
    section("Important interpretation notes")
    st.info("The target column MedHouseVal is measured in units of $100,000. The prediction screen converts the model output into a dollar-formatted estimate.")
    st.warning("This is an educational machine-learning project. Its estimates are based on an older public dataset and should not be used as current real-estate valuations.")
    st.markdown("**Data source:** California Housing dataset distributed through scikit-learn.  \n**Core stack:** Python · pandas · NumPy · scikit-learn · Plotly · Streamlit.")
    st.download_button("Download regression results (CSV)", reg_results.to_csv(index=False).encode("utf-8"),
                       file_name="regression_results.csv", mime="text/csv")
    st.download_button("Download classification results (CSV)", class_results.to_csv(index=False).encode("utf-8"),
                       file_name="classification_results.csv", mime="text/csv")

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown('<div class="small-note">CaliHome Analytics · Educational machine-learning project · California Housing dataset</div>',
            unsafe_allow_html=True)
