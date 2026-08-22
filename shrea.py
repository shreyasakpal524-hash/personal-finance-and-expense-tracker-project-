import streamlit as st 
import pandas as pd 
import matplotlib.pyplot as plt 
import openpyxl

st.set_page_config(
    page_title="Personal Finance & Expense Tracker",
    page_icon='https://cdn-icons-png.flaticon.com/128/2830/2830284.png', 
    layout='wide',
    initial_sidebar_state='expanded'
)
@st.cache_data
def load_data():
  df=pd.read_excel("personal_finance_expense_tracker.xlsx") 
  df['Date'] = pd.to_datetime(df['Date']) 
  return df

data=load_data()
#st.dataframe(data)

st.sidebar.title("Personal Finance & Expense Tracker")

min_year=data['Date'].dt.year.min() 
max_year=data['Date'].dt.year.max()

date_range=st.sidebar.slider("Choose Year",
                             value=(min_year, max_year),
                             min_value=min_year,
                             max_value=max_year,
                             key='year_range')

category=st.sidebar.multiselect("Category",
                                data['Category'].unique(),
                                key='category')

txn_type=st.sidebar.multiselect("Transaction Type",
                                 data['Transaction_Type'].unique(),
                                 key='txn_type')

payment_method=st.sidebar.multiselect("Payment Method",
                                      data['Payment_Method'].unique(),
                                      key='payment_method')

filtered_df=data[(data['Date'].dt.year>=date_range[0])& 
                 (data['Date'].dt.year<=date_range[1])]

if category:
  filtered_df=filtered_df[filtered_df['Category'].isin(category)]
if txn_type:
  filtered_df=filtered_df[filtered_df['Transaction_Type'].isin(txn_type)] 
if payment_method:
  filtered_df=filtered_df[filtered_df['Payment_Method'].isin(payment_method)]

st.sidebar.divider() 
st.sidebar.caption("Personal Finance Data(2023-2025)\n Thanks For Visting")

col1,col2,col3,col4=st.columns(4)

total_income=filtered_df.loc[filtered_df['Transaction_Type'] == 'Income','Amount'].sum() 
total_expense=filtered_df.loc[filtered_df['Transaction_Type'] == 'Expense','Amount'].sum() 
net_savings = total_income - total_expense
col1.metric(label="Total Income",value=f"${total_income:,.2f}")
col2.metric(label="Total Expense",value=f"${total_expense:,.2f}")
col3.metric(label="Net Savings", value=f"{net_savings:,.2f}")
col4.metric(label="Total Transaction",value=f"{filtered_df['Transaction_ID'].count()}")

st.divider()

tab1,tab2,tab3=st.tabs(["Dashboard","Insight","Raw Data"])
with tab1:
  col1,col2=st.columns(2)
  with col1:
    st.subheader("Top 10 Spending Categories")
    top_categories=(filtered_df[filtered_df['Transaction_Type']=='Expense'] 
                    .groupby("Category")["Amount"].sum() 
                    .sort_values(ascending=False).head(10))

    fig,ax=plt.subplots(figsize=(6,4))
    ax.barh(top_categories.index,top_categories.values)
    plt.xticks(rotation=45)
    plt.title("Top 10 Spending Categories")
    ax.invert_yaxis()
    plt.tight_layout()
    st.pyplot(fig)

  with col2:
    st.subheader("Top 10 Merchants")
    top_merchants=(filtered_df[filtered_df['Transaction_Type']=='Expense'] 
                      .groupby("Merchant") ["Amount"].sum() 
                      .sort_values(ascending=False).head(10))

    fig,ax=plt.subplots(figsize=(6,4))
    ax.barh(top_merchants.index,top_merchants.values)
    plt.xticks(rotation=45)
    plt.title("Top 10 Merchants")
    plt.tight_layout()
    st.pyplot(fig)

st.divider()
left,right=st.columns(2)
with left:
  st.subheader("Payment Method Split")
  payment_split=filtered_df.groupby("Payment_Method")['Amount'].sum().sort_values(ascending=False)

  fig,ax=plt.subplots(figsize=(6,4))
  ax.pie(payment_split.values,labels=payment_split.index, autopct='%1.1f%%',
         wedgeprops={"width":0.7})
  plt.title("Payment Method Split")
  st.pyplot(fig)

with right:
  st.subheader("Monthly Expense Vs Expense")
  monthly=filtered_df.copy()
  monthly['Month_Year']=monthly['Date'].dt.to_period('M').astype(str) 
  monthly_summary = monthly.groupby(['Month_Year', 'Transaction_Type'])['Amount'].sum().unstack(fill_value=0)

  fig,ax=plt.subplots(figsize=(6,4))
  if 'Income' in monthly_summary.columns:
    ax.plot(monthly_summary.index, monthly_summary['Income'], marker='o', label='Income')
  if 'Expense' in monthly_summary.columns:
    ax.plot(monthly_summary.index, monthly_summary['Expense'], marker='o', label='Expense')
plt.xticks(rotation=45)
plt.title("Monthly Income Vs Expense")
plt.legend()
plt.tight_layout()
st.pyplot(fig)
with tab2:
  st.subheader("Top 10 Cities by Spending")
  top_cities=(filtered_df[filtered_df['Transaction_Type']=='Expense']
              .groupby("City")["Amount"].sum()
              .sort_values(ascending=False).head(10))
fig,ax=plt.subplots(figsize=(8,4))
ax.bar(top_cities.index, top_cities.values)
plt.xticks(rotation=60,ha='right')
plt.title("Top 10 Cities by Spending")
plt.tight_layout()
st.pyplot(fig)

st.subheader("Recurring Vs One-Time Transactions") 
recurring_split=filtered_df['Is_Recurring'].value_counts()

fig,ax=plt.subplots(figsize=(5,4))
ax.pie(recurring_split.values, labels=recurring_split.index, autopct='%1.1f%%') 
plt.title("Recurring Vs One-Time")
st.pyplot(fig)

with tab3: 
  st.dataframe(filtered_df)
