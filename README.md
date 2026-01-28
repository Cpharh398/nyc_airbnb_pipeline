# nyc_airbnb_pipeline

A full end-to-end data pipeline for cleaning and analyzing new yock city Airbnb listings data using PySpark, PostgreSQL, and MinIO (S3 compatible data lake).
This project demonstrates how to extract unclean data from CSV files, store it in a data lake, clean and transform it with Spark, and persist it to a relational database  all within a Dockerized environment.

## Features
* Data Extraction: Load Airbnb listing data from CSV files into a raw data lake (S3/MinIO).
* Data Cleaning: Remove incomplete records, cast price to numeric, and handle missing values.
* Data Aggregation: Aggregate listings by neighbourhood_group, collect listing names and prices, and identify the most Booked neighbourhoods.
* Data Storage: Persist cleaned and aggregated data to PostgreSQL for analytics.
* Dockerized Setup: Runs Spark, MinIO, and PostgreSQL with Docker Compose for easy deployment.



## Tech Stack
PySpark - distributed data processing and transformation
PostgreSQL - relational database storage
MinIO - local S3 compatible object storage
Docker & Docker Compose - containerization and orchestration

# Getting Started
```
git clone https://github.com/<your-username>/nyc-airbnb-pipeline.git

cd nyc-airbnb-pipeline

docker-compose up -d
```
> This will start:
> Spark – for cleaning and transforming data
> PostgreSQL – database for cleaned listings
> MinIO – local object storage for raw and cleaned data

### Add raw Airbnb data to MinIO
```
# Set MinIO alias
docker exec -it minio mc alias set local http://localhost:9000 minio minio123

# Create bucket
docker exec -it minio mc mb local/air-bnb-pipeline

# Upload CSV file
docker exec -it minio mc cp data/listings.csv local/air-bnb-pipeline/raw/nyc_airbnb/
```

### Run the Spark ETL script
```
docker exec -it spark spark-submit /app/clean_data.py

```
This will:
Read raw data from MinIO
Clean and transform the data
Store cleaned data back to MinIO (clean/ path)
Persist aggregated results into PostgreSQL

### Query Cleaned Data

```
docker exec -it postgres psql -U postgres -d analytics
```
## Useful commands:
```
> List tables
\dt

> Preview cleaned listings
SELECT * FROM airbnb_listings LIMIT 10;
```

## Todo
* Add Airflow DAGs to orchestrate the ETL pipeline automatically.
* Include unit tests for PySpark transformations.

