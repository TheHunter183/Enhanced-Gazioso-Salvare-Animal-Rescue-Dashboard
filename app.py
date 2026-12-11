"""
Entry point for the Dash application. This file initializes the Dash app, sets up the layout, and registers the callbacks. It also connects to the MongoDB database using the AnimalShelter class and retrieves the initial data to be displayed in the app.

"""


from dash import Dash
import pandas as pd


#Import the separate modules.
from server.layout import get_layout
from components.callbacks import register_callbacks
from components.database import AnimalShelter

#Initialize the Dash app
app = Dash(__name__)
app.config.suppress_callback_exceptions = True

#Initialize the Database (model)
db = AnimalShelter()

#Gets the initial data to load into the Pandas DataFrame
cursor = db.read({})
df = pd.DataFrame.from_records(cursor)

#drops the _id column if present
if '_id' in df.columns:
    df =df.drop(columns=['_id'])


#Initialize the Layout (view)
app.layout = get_layout(df)

#Initialize the Callbacks (Controller)
register_callbacks(app, df)

if __name__ == '__main__':
    app.run(debug=True)