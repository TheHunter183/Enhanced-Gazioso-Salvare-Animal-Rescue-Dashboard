import pandas as pd 
import plotly.express as px
import dash_leaflet as dl
from dash import html, dcc
from dash.dependencies import Input, Output
from components.algorithms import rank_animals

def register_callbacks(app, df): 


    @app.callback(
        [Output('datatable-id','data'),
        Output('datatable-id','columns')],
        [Input('filter-type', 'value')]
    )
    def update_dashboard(filter_type):

        ## displays orignal dataset with not match score if reset or just started
        if filter_type == 'All' or not filter_type:
            dff = df.copy()
        else:
            # Runs the weighted scoring and ranking algorithm
            dff = rank_animals(df, filter_type)

        #  rebuilds the columns so Match Score appears or disappears 
        columns = [
            {"name": i, "id": i, "deletable": False, "selectable": True} 
            for i in dff.columns
        ]
        return dff.to_dict('records'), columns


    # Display the breeds of animal based on quantity represented in
    # the data table
    @app.callback(
        Output('graph-id', "children"),
        [Input('datatable-id', "derived_virtual_data")])
    def update_graphs(viewData):
    
        if viewData is None:
            return[]
        
        
        dff = pd.DataFrame(viewData)
        
        if 'breed' not in dff.columns:
            return []

        top_breeds = dff['breed'].value_counts().nlargest(10).reset_index()
        top_breeds.columns = ['breed', 'count']

        return [
            dcc.Graph(            
                figure = px.pie(top_breeds, names='breed', values='count', title='Top Breeds', color_discrete_sequence=px.colors.sequential.RdBu, hole = 0.3)
        )    
        ]
        
    #This callback will highlight a cell on the data table when the user selects it
    @app.callback(
        Output('datatable-id', 'style_data_conditional'),
        [Input('datatable-id', 'selected_columns')]
    )
    def update_styles(selected_columns):
        
        return [{
            'if': { 'column_id': i },
            'background_color': '#D2F3FF'
        } for i in selected_columns]


    # This callback updates the geo-location chart for the selected data entry
    # derived_virtual_data will be the set of data available from the datatable in the form of 
    # a dictionary.
    # derived_virtual_selected_rows will be the selected row(s) in the table in the form of
    # a list. For this application, we are only permitting single row selection so there is only
    # one value in the list.
    # The iloc method allows for a row, column notation to pull data from the datatable
    @app.callback(
        Output('map-id', "children"),
        [Input('datatable-id', "derived_virtual_data"),
        Input('datatable-id', "derived_virtual_selected_rows")])
    def update_map(viewData, index):  
        
        if viewData is None:
            return
        elif index is None:
            return
        
        dff = pd.DataFrame(viewData)
        # Because we only allow single row selection, the list can be converted to a row index here
        if len(dff) == 0:
            return [html.P("No records match the current filter.")]
        
        if index is None or len(index) == 0:
            row = 0
        else:
            row = index[0]


        try:
            ##variables for dogs location so map jumps to selected dog
            dog_lat = dff.iloc[row]['location_lat']
            dog_long = dff.iloc[row]['location_long']
            dog_name = dff.iloc[row]['name']
            dog_breed = dff.iloc[row]['breed']
            
            # Austin TX is at [30.75,-97.48]
            return [
                dl.Map(id=f'map-{dog_lat}-{dog_long}',style={'width': '1000px', 'height': '500px'},
            center=[dog_lat, dog_long], zoom=12, children=[
                dl.TileLayer(id="base-layer-id"),
                # Marker with tool tip and popup
               
                dl.Marker(position=[dog_lat,dog_long],
                    children=[
                    dl.Tooltip(dog_breed),
                    dl.Popup([
                        html.H1(f"Name: {dog_name}"),
                        html.P(f"Breed: {dog_breed}")
                ])
            ])
        ])
        ]
        except IndexError: ##defense against an error trap
            return [html.P("Error: Cannot load map coordinates for this animal.")]