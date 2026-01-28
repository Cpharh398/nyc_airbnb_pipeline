from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, collect_list, desc, row_number
from pyspark.sql.window import Window
import os

# MinIO S3 settings
os.environ["AWS_ACCESS_KEY_ID"] = "minio"
os.environ["AWS_SECRET_ACCESS_KEY"] = "minio123"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

spark = (
    SparkSession.builder
    .appName("Airbnb Clean")
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config("spark.hadoop.fs.s3a.access.key", "minio")
    .config("spark.hadoop.fs.s3a.secret.key", "minio123")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .getOrCreate()
)

# Paths
raw_path = "s3a://air-bnb-pipeline/raw/nyc_airbnb/*.csv"
clean_path = "s3a://air-bnb-pipeline/clean/nyc_airbnb/"

# Read CSV
df = spark.read.option("header", "true").option("inferSchema", "true").csv(raw_path)

# Cleaning example
df_clean = df.dropna(subset=["name", "price"]).withColumn("price", col("price").cast("double"))

window_spec = Window.partitionBy("neighbourhood_group").orderBy(desc("listing_count"))

df_most_booked = (
    df_clean.groupBy("neighbourhood_group", "neighbourhood")
    .agg(count("*").alias("listing_count"))
    .withColumn("rank", row_number().over(window_spec))
    .filter(col("rank") == 1)  # keep only the top neighbourhood per group
    .select("neighbourhood_group", "neighbourhood", "listing_count")
)

# Step 2: Aggregate all names and prices per neighbourhood_group
df_grouped = (
    df_clean.groupBy("neighbourhood_group")
    .agg(
        count("*").alias("num_listings"),
        collect_list("name").alias("listing_names"),
        collect_list("price").alias("prices")
    )
)

# Step 3: Join to add the most booked neighbourhood info
df_summary = df_grouped.join(df_most_booked, on="neighbourhood_group", how="left")

df_summary.show(truncate=False)

# Write to MinIO (Parquet)
df_summary.write.mode("overwrite").parquet(clean_path)

# Write to Postgres
df_summary.write \
    .format("jdbc") \
    .option("url", "jdbc:postgresql://postgres:5432/analytics") \
    .option("dbtable", "airbnb_listings") \
    .option("user", "postgres") \
    .option("password", "postgres") \
    .option("driver", "org.postgresql.Driver") \
    .mode("append") \
    .save()

print("Pipeline complete")
