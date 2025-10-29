
import pandas as pd
import numpy as np
import os
import streamlit as st
import plotly.express as px
import warnings 
warnings.filterwarnings('ignore')
from datetime import datetime
print("All Libraries Loaded Successfully")

st.set_page_config(page_title="Data Analysis Dashboard", layout="wide",page_icon="📉")

st.title(":file_folder: Data Analysis Dashboard")
st.markdown("<h3 style ='text-align :center','color: green','hight : 100px','width : 20px','backgroun : green','padding_top :15px'>" \
"📉 This dashboard provides insights into the dataset through various visualizations and statistics."\
"</h3>", unsafe_allow_html=True )
# st.markdown("<h3>Data Overview</h3>", unsafe_allow_html=True)


df=pd.read_excel("C:\\Users\\mahat\\Downloads\\Online Retail.xlsx")

import sqlite3 as sq3
conn=sq3.connect('DataBase')
df.to_sql('org_table',conn,if_exists='replace',index=False)
sql="SELECT * FROM org_table"
df=pd.read_sql(sql,conn)

# st.dataframe(df)

clean_sql="select distinct * from org_table where Description is not null and CustomerId is not null and Quantity >=0 and UnitPrice>0 and Description not like '%?%' and Description != 'MISSING'"
st.markdown("<h3>Cleaned Data Overview</h3>", unsafe_allow_html=True)
clean_df=pd.read_sql(clean_sql,conn)

# st.dataframe(clean_df)

data=clean_df.copy()
data['InvoiceDate']=pd.to_datetime(data['InvoiceDate'])
data['year']=data['InvoiceDate'].dt.year
data['month']=data['InvoiceDate'].dt.month
data['day']=data['InvoiceDate'].dt.day
data['time']=data['InvoiceDate'].dt.time

data.drop('InvoiceDate',axis=1,inplace=True)

data.to_sql('table1',conn,if_exists='replace',index=False)

st.dataframe(data)
st.sidebar.header("FILTER OPTIONS")

select_year=st.sidebar.multiselect(
    'Select Year',
    options=data['year'].unique().tolist(),
    default=data['year'].unique().tolist()
    )

# select_month=st.sidebar.slider(
#     'Select Month',
#     min_value=1,
#     max_value=12
#     )
# st.write(df["Country"].unique())

unwanted_country=st.sidebar.multiselect(
    'Select Countrys that excluded to main analysis',
    options=data["Country"].unique().tolist(),
    default=["United Kingdom"]
     )
temp_table=pd.DataFrame({'country': unwanted_country})
temp_table.to_sql('unwanted_country',conn,if_exists='replace',index=False)
temp_table=pd.DataFrame({'year':select_year})
temp_table.to_sql('select_year',conn,if_exists='replace',index=False)


sql_qry=f"select * from table1 where year in (select year from select_year) and Country not in (select country from unwanted_country)"
temp_df=pd.read_sql(sql_qry,conn)
temp_df.to_sql('table2',conn,if_exists='replace',index=False)

st.markdown(f"<h3 style='text_alig':center'>Revenu with {select_year}</h3>", unsafe_allow_html=True)

col1, col2,col3=st.columns([2,1,1])

import altair as alt

with col1:
    sql_qry=f"select month, sum(Quantity*UnitPrice) as Revenu,sum(Quantity) as sum_quantity from table2 group by month order by month"
    rev=pd.read_sql(sql_qry,conn)
    line1=alt.Chart(rev).mark_line().encode(
        x='month',
        y='Revenu'
        # ,color=alt.value('blue'),
        # tooltip=['month','Revenu']  
        ).transform_calculate(
            type='"Revenu"'
        )
    line2=alt.Chart(rev).mark_line().encode(
        x='month',
        y='sum_quantity'
        # ,color=alt.value('orange'),
        # tooltip=['month','sum_quantity']
        ).transform_calculate(
            type='"Quantity"' 
            )
    chart=alt.layer(line1,line2).encode(color='type:N')
    st.altair_chart(chart, use_container_width=True)


with col2:
    top_10_country=f"select Country, sum(Quantity*UnitPrice) as Revenu from table2 where Country != 'United Kingdom' group by Country order by Revenu desc limit 10"
    top_10_countri_df=pd.read_sql(top_10_country,conn)
    st.markdown(f"<h3 style='text_alig':center'>Top 10 Country Revenu for {select_year}</h3>", unsafe_allow_html=True)
    st.dataframe(top_10_countri_df)

with col3:
    sql_qry=f"select CustomerID, sum(Quantity*UnitPrice) as Revenu,sum(Quantity) as Total_Quantity from table2 where country != 'United Kingdom' group by CustomerID order by Revenu desc limit 10"
    top_10_customer_df=pd.read_sql(sql_qry,conn)
    st.markdown(f"<h3 style='text_alig':center'>Top 10 Customer Revenu for {select_year}</h3>", unsafe_allow_html=True)
    st.dataframe(top_10_customer_df)


col4,col5=st.columns(2)
with col4:
    sql_qunt=f"select Country,sum(Quantity*Unitprice) as Revenu, sum(Quantity) as Total_Quantity from table2 where Country != 'United Kingdom' group by Country order by Total_Quantity desc limit 10"
    top_10_country=pd.read_sql(sql_qunt,conn)
    st.markdown(f"<h3 style='text_alig':center'>Top 10 Country's Quantity and revenu for {select_year}</h3>", unsafe_allow_html=True)
    line1=alt.Chart(top_10_country).mark_bar().encode(
        x='Country',
        y='Total_Quantity'
        # ,color=alt.value('green'),
        # tooltip=['Country','Total_Quantity','Revenu']
        
        ).transform_calculate(
            type='"Total_Quantity"'
        )
    bar2=alt.Chart(top_10_country).mark_line().encode(
        x='Country',
        y='Revenu'
        # ,color=alt.value('purple'),
        # tooltip=['Country','Revenu','Total_Quantity']   
        ).transform_calculate(
            type='"Revenu"'
        )
    chart=alt.layer(line1,bar2).encode(color='type:N')
    st.altair_chart(chart,use_container_width=True)

list1=temp_df['Country'].unique().tolist()

country_name=st.sidebar.selectbox(
    'Select Country for Top 10 Product Analysis',
    options=list1,
    index=list1.index('Netherlands')
    )
temp_df=pd.DataFrame({'country': [country_name]})
country_product=country_name
temp_df.to_sql('country_name',conn,if_exists='replace',index=False)
with col5:
    sql_qry=f"select Description, sum(Quantity*UnitPrice) as Revenu,sum(Quantity) as Total_Quantity from table2 where Country in (select country from country_name) group by Description order by Revenu desc limit 10"
    top_10_product_df=pd.read_sql(sql_qry,conn)
    st.markdown(f"<h3 style='text_alig':center'>Top 10 Product Revenu for {country_product} in {select_year} duration</h3>", unsafe_allow_html=True)
    st.dataframe(top_10_product_df)
 


