import pandas as pd
import pylab as pl
import numpy as np
import scipy.optimize as opt
import statsmodels.api as sm
from sklearn import preprocessing
import category_encoders as ce
from sklearn.ensemble import  GradientBoostingClassifier,RandomForestClassifier 
from sklearn.linear_model import LogisticRegression 
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
'exec(% matplotlib inline)'
from sklearn.metrics import accuracy_score
import matplotlib.pyplot as plt
import matplotlib.mlab as mlab

from sklearn.model_selection import train_test_split
import seaborn as sns

# dataset
disease_df = pd.read_csv("framingham.csv")
print(disease_df.shape)
disease_df.drop(['education'], inplace = True, axis = 1)
disease_df.rename(columns ={'male':'Sex_male'}, inplace = True)

print(disease_df)

# removing NaN / NULL values
disease_df.dropna(axis = 0, inplace = True)
print(disease_df, disease_df.shape)
print(disease_df.TenYearCHD.value_counts())

X = np.asarray(disease_df[['age', 'Sex_male', 'cigsPerDay', 
                           'totChol', 'sysBP', 'glucose']])
y = np.asarray(disease_df['TenYearCHD'])

X = preprocessing.StandardScaler().fit(X).transform(X)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0) 


print ('Train set:', X_train,  y_train.shape)
print ('Test set:', X_test.shape,  y_test.shape)
logreg = LogisticRegression()
logreg.fit(X_train, y_train)
y_pred = logreg.predict(X_test)

print('Accuracy of the model is =', 
      accuracy_score(y_test, y_pred))

# plt.figure(figsize=(7, 5))
# print(disease_df)
# sns.countplot(x='TenYearCHD', data=disease_df)
# plt.show()

male = 0
age = 42
cigsPerDay=30
totChol=190
sysBP=108
glucose=85


handle_data = pd.DataFrame({
    'male': [male],
    'age': [age],
    'cigsPerDay':[cigsPerDay],
    'totChol':[totChol],
    'sysBP':[sysBP],
    'glucose':[glucose]
})

predicted_tenyearchd = logreg.predict(handle_data)
print(f"The TenyearCHD for '{age}' age is: {predicted_tenyearchd[0]}")




# for name, model in models.items():
#     model.fit(X_train, y_train)
    
#     y_pred = model.predict(X_test)
    
#     mae = mean_absolute_error(y_test, y_pred)
#     mse = mean_squared_error(y_test, y_pred)
#     rmse = np.sqrt(mse)
#     r2_test = r2_score(y_test, y_pred)
    
#     print(f"Model: {name}")
#     print(f"MAE: {mae:.2f}")
#     print(f"MSE: {mse:.2f}")
#     print(f"RMSE: {rmse:.2f}")
#     print(f"R²: {r2_test:.2f}")
#     print()




# This code is modified by Susobhan Akhuli
# 
# laste = disease_df['TenYearCHD'].plot()
# plt.show(laste)

