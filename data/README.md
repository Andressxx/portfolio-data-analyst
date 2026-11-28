# Datos

Los datasets no se incluyen en el repositorio: se descargan gratis desde Kaggle (hace falta una cuenta) y se colocan aquí.

| Proyecto | Dataset | Fichero(s) que hay que dejar en esta carpeta |
|---|---|---|
| 01 · Fraude | [Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) | `creditcard.csv` |
| 02 · Churn | [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) | `WA_Fn-UseC_-Telco-Customer-Churn.csv` |
| 03 · Olist | [Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | los CSV del zip, dentro de `olist/` |
| 04 · Aviación | [Aviation Accident Database & Synopses](https://www.kaggle.com/datasets/khsamaha/aviation-accident-database-synopses) | `AviationData.csv` |

Estructura esperada:

```
data/
├── creditcard.csv
├── WA_Fn-UseC_-Telco-Customer-Churn.csv
├── AviationData.csv
└── olist/
    ├── olist_orders_dataset.csv
    ├── olist_order_items_dataset.csv
    ├── olist_customers_dataset.csv
    ├── olist_products_dataset.csv
    ├── olist_sellers_dataset.csv
    ├── olist_order_reviews_dataset.csv
    └── product_category_name_translation.csv
```
