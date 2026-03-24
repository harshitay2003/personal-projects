import pandas as pd
import numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.ensemble import  GradientBoostingClassifier,RandomForestClassifier
from sklearn.model_selection import train_test_split
import category_encoders as ce


df = pd.read_csv('Cleaned_swiggy.csv')


X = df.iloc[:, 0:3]
y = df.iloc[:, 3]

 

encoder = ce.TargetEncoder(cols=['ID','Area', 'Restaurant'])
X_encoded=encoder.fit_transform(X,y)

print(X_encoded)



X_encoded_df = pd.DataFrame(X_encoded, columns=encoder.get_feature_names_out())

X_train, X_test, y_train, y_test = train_test_split(X_encoded_df, y, test_size=0.2, random_state=0)

models = {

    "Random Forest Classifier": GradientBoostingClassifier()

}

for name, model in models.items():
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2_test = r2_score(y_test, y_pred)
    
    print(f"Model: {name}")
    print(f"MAE: {mae:.2f}")
    print(f"MSE: {mse:.2f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"R²: {r2_test:.2f}")
    print()


id = 5862
restaurant = "Basheer Bagh"
area_name = "Meghacity"

handle_data = pd.DataFrame({
    'ID': [id],
    'Area': [area_name],
    'Restaurant': [restaurant]
})

handle_data_encoded = encoder.transform(handle_data)
handle_data_encoded_df = pd.DataFrame(handle_data_encoded, columns=encoder.get_feature_names_out())

best_model = models["Random Forest Classifier"] 
predicted_price = best_model.predict(handle_data_encoded_df)

print(f"The predicted price for handle '{area_name}' is: ${predicted_price[0]:.2f}")


# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
# from sklearn.model_selection import train_test_split
# from sklearn.preprocessing import OneHotEncoder
# from sklearn.linear_model import LinearRegression
# from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# df = pd.read_csv('Cleaned_swiggy.csv')

# X = df.iloc[:100, 0:3]  
# y = df.iloc[:100, 3] 
# print(X)
# print(y)
# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
# print(y_train)
# print(y_test)

# encoder = OneHotEncoder(sparse_output=False, drop='first', handle_unknown='ignore')
# print(y_train)
# X_train_encoded = encoder.fit_transform(X_train)
# X_test_encoded = encoder.transform(X_test)

# X_train_encoded_df = pd.DataFrame(X_train_encoded, columns=encoder.get_feature_names_out())
# X_test_encoded_df = pd.DataFrame(X_test_encoded, columns=encoder.get_feature_names_out())

# regressor = LinearRegression()
# regressor.fit(X_train_encoded_df, y_train)

# id="1050"
# restaurant="Nagarjuna Chimney"
# area_name = "Jayanagar" 

# handle_data = pd.DataFrame({
#     'ID': [id],
#     'Area': [area_name],
#     'Restaurant': [restaurant]
# })

# handle_data_encoded = encoder.transform(handle_data)
# handle_data_encoded_df = pd.DataFrame(handle_data_encoded, columns=encoder.get_feature_names_out())
# predicted_price = regressor.predict(handle_data_encoded_df)

# print(f"The predicted price for handle '{area_name}' is: ${predicted_price[0]:.2f}")

# y_pred_test = regressor.predict(X_test_encoded_df)
# y_pred_train = regressor.predict(X_train_encoded_df)


# mae_test = mean_absolute_error(y_test, y_pred_test)
# mse_test = mean_squared_error(y_test, y_pred_test)
# rmse_test = np.sqrt(mse_test)
# r2_test = r2_score(y_test, y_pred_test)

# mae_train = mean_absolute_error(y_train, y_pred_train)
# mse_train = mean_squared_error(y_train, y_pred_train)
# rmse_train = np.sqrt(mse_train)
# r2_train = r2_score(y_train, y_pred_train)

# print("Test MAE:", mae_test)
# print("Test MSE:", mse_test)
# print("Test RMSE:", rmse_test)
# print("Test R²:", r2_test)

# print("Train MAE:", mae_train)
# print("Train MSE:", mse_train)
# print("Train RMSE:", rmse_train)
# print("Train R²:", r2_train)

# plt.figure(figsize=(14, 6))
# plt.subplot(1, 2, 1)
# sns.scatterplot(x=y_train, y=y_pred_train, color='blue', label='Training data')
# plt.plot([y_train.min(), y_train.max()], [y_train.min(), y_train.max()], 'r--', label='Perfect fit')
# plt.xlabel('Actual Prices (Training Data)')
# plt.ylabel('Predicted Prices (Training Data)')
# plt.title('Training Data: Actual vs Predicted')
# plt.legend()

# plt.subplot(1, 2, 2)
# sns.scatterplot(x=y_test, y=y_pred_test, color='green', label='Test data')
# plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', label='Perfect fit')
# plt.xlabel('Actual Prices (Test Data)')
# plt.ylabel('Predicted Prices (Test Data)')
# plt.title('Test Data: Actual vs Predicted')
# plt.legend()

# plt.tight_layout()
# plt.show()

