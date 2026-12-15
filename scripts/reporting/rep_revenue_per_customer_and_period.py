#!/usr/bin/env python
# coding: utf-8

# In[1]:


# Run the following commands once, in order to install libraries - DO NOT Uncomment this line.

# Uncomment below lines

# !pip3 install --upgrade pip
# !pip install google-cloud-bigquery
# !pip install pandas-gbq -U
# !pip install db-dtypes
# !pip install packaging --upgrade


# In[2]:


# Import libraries
from google.cloud import bigquery
import pandas as pd
from pandas_gbq import to_gbq
import os

print('Libraries imported successfully')


# In[3]:


# Set the environment variable for Google Cloud credentials
# Place the path in which the .json file is located.

# Example (if .json is located in the same directory with the notebook)
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "at-arch-416714-6f9900ec7.json"

# -- YOUR CODE GOES BELOW THIS LINE

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\kosta\gcp_credentials\kostas-gcp.json" # Edit path

# -- YOUR CODE GOES ABOVE THIS LINE


# In[4]:


# Set your Google Cloud project ID and BigQuery dataset details

# -- YOUR CODE GOES BELOW THIS

project_id = 'project-c5d5c415-5e8e-431e-982' # Edit with your project id
dataset_id = 'reporting_db' # Modify the necessary schema name: staging_db, reporting_db etc.
table_id = 'rep_revenue_per_customer_and_period' # Modify the necessary table name: stg_customer, stg_city etc.

# -- YOUR CODE GOES ABOVE THIS LINE


# In[5]:


# Create a BigQuery client
client = bigquery.Client(project=project_id)

# -- YOUR CODE GOES BELOW THIS LINE

# Define your SQL query here
query = """
with payments as (
    select *
    from `project-c5d5c415-5e8e-431e-982.staging_db.stg_payment`
)

, rentals as (
    select *
    from `project-c5d5c415-5e8e-431e-982.staging_db.stg_rental`
)

, inventory as (
    select *
    from `project-c5d5c415-5e8e-431e-982.staging_db.stg_inventory`
)

, films as (
    select *
    from `project-c5d5c415-5e8e-431e-982.staging_db.stg_film`
)

, revenue as (
    select
        payments.customer_id
        , payments.payment_date
        , payments.payment_amount
    from payments
    inner join rentals
        on payments.rental_id = rentals.rental_id
    inner join inventory
        on rentals.inventory_id = inventory.inventory_id
    inner join films
        on inventory.film_id = films.film_id
    where films.film_title != 'GOODFELLAS SALUTE'
)

, revenue_per_customer_and_period as (
    select
        customer_id
        , 'Day' as reporting_period
        , date_trunc(date(payment_date), day) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2,3

    union all

    select
        customer_id
        , 'Month' as reporting_period
        , date_trunc(date(payment_date), month) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2,3

    union all

    select
        customer_id
        , 'Year' as reporting_period
        , date_trunc(date(payment_date), year) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2,3
)

, final as (
    select
        customer_id
        , reporting_period
        , reporting_date
        , total_revenue
    from revenue_per_customer_and_period
    where total_revenue > 0
)

select * from final
"""

# -- YOUR CODE GOES ABOVE THIS LINE

# Execute the query and store the result in a dataframe
df = client.query(query).to_dataframe()

# Explore some records
df.head()


# In[6]:


# Define the full table ID
full_table_id = f"{project_id}.{dataset_id}.{table_id}"

# -- YOUR CODE GOES BELOW THIS LINE
# Define table schema based on the project description

schema = [
    bigquery.SchemaField('customer_id', 'INTEGER'),
    bigquery.SchemaField('reporting_period', 'STRING'),
    bigquery.SchemaField('reporting_date', 'DATE'),
    bigquery.SchemaField('total_revenue', 'NUMERIC'),
    ]

# -- YOUR CODE GOES ABOVE THIS LINE


# In[ ]:




