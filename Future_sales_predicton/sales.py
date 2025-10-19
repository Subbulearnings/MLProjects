import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

df = pd.read_csv('advertising.csv')
print(df.head())
data_cor = df.corr()
print(data_cor['Sales'].sort_values(ascending=False))

x_data = df[['TV','Radio','Newspaper']]
y_data = df['Sales']
x_train, x_test, y_train, y_test = train_test_split(x_data, y_data, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(x_train, y_train)
print(model.score(x_test, y_test))

