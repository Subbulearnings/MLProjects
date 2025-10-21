import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("tips.csv")
print(df.head)

print(df.isnull().sum().sum())

le = LabelEncoder()
df['sex'] = le.fit_transform(df['sex'])
df['smoker'] =  le.fit_transform(df['smoker'])
df['day'] = le.fit_transform(df['day'])
df['time'] = le.fit_transform(df['time'])
print(df.describe())
corr_mat = df.corr()
print(corr_mat['tip'].sort_values(ascending=False))

standardScaler_obj = StandardScaler()
df["total_bill"] = standardScaler_obj.fit_transform(df[['total_bill']])
df['tip']  = standardScaler_obj.fit_transform(df[['tip']])
x_data = df[['total_bill','size']]
y_data = df['tip']


print(df.head)
x_train, x_test, y_train, y_test = train_test_split(x_data, y_data,test_size = 0.2, random_state = 42)

regressor = LinearRegression()
regressor.fit(x_train, y_train)
y_pred = regressor.predict(x_test)
print(regressor.score(x_test, y_test))


rf = RandomForestRegressor(random_state=42)
rf.fit(x_train, y_train)
print(rf.score(x_test,y_test))
