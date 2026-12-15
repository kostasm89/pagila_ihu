#!/usr/bin/env python
# coding: utf-8

# In[1]:


# Run the following commands once, in order to install libraries

# !pip3 install --upgrade pip
# !pip install google-cloud-bigquery
# !pip install pandas-gbq -U
# !pip install db-dtypes
# !pip install packaging --upgrade


# In[2]:


from google.cloud import bigquery
import pandas as pd
from pandas_gbq import to_gbq
import os

print('Libraries imported successfully')


# In[3]:


os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\kosta\gcp_credentials\kostas-gcp.json"


# In[4]:


project_id = 'project-c5d5c415-5e8e-431e-982'
dataset_id = 'reporting_db'
table_id = 'rep_revenue_per_period'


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

, reporting_dates as (
    select *
    from `project-c5d5c415-5e8e-431e-982.reporting_db.reporting_periods_table`
    where reporting_period in ('Day','Month','Year')
)

, revenue as (
    select
        payments.payment_date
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

, revenue_per_period as (
    select
        'Day' as reporting_period
        , date_trunc(date(payment_date), day) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2

    union all

    select
        'Month' as reporting_period
        , date_trunc(date(payment_date), month) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2

    union all

    select
        'Year' as reporting_period
        , date_trunc(date(payment_date), year) as reporting_date
        , sum(payment_amount) as total_revenue
    from revenue
    group by 1,2
)

, final as (
    select
        reporting_dates.reporting_period
        , reporting_dates.reporting_date
        , coalesce(revenue_per_period.total_revenue,0) as total_revenue
    from reporting_dates
    left join revenue_per_period
        on reporting_dates.reporting_period = revenue_per_period.reporting_period
        and reporting_dates.reporting_date = revenue_per_period.reporting_date
    where reporting_dates.reporting_period = 'Day'

    union all

    select
        reporting_dates.reporting_period
        , reporting_dates.reporting_date
        , coalesce(revenue_per_period.total_revenue,0) as total_revenue
    from reporting_dates
    left join revenue_per_period
        on reporting_dates.reporting_period = revenue_per_period.reporting_period
        and reporting_dates.reporting_date = revenue_per_period.reporting_date
    where reporting_dates.reporting_period = 'Month'

    union all

    select
        reporting_dates.reporting_period
        , reporting_dates.reporting_date
        , coalesce(revenue_per_period.total_revenue,0) as total_revenue
    from reporting_dates
    left join revenue_per_period
        on reporting_dates.reporting_period = revenue_per_period.reporting_period
        and reporting_dates.reporting_date = revenue_per_period.reporting_date
    where reporting_dates.reporting_period = 'Year'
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
    bigquery.SchemaField('reporting_period', 'STRING'),
    bigquery.SchemaField('reporting_date', 'DATE'),
    bigquery.SchemaField('total_revenue', 'NUMERIC'),
    ]

# -- YOUR CODE GOES ABOVE THIS LINE


# In[ ]:




