"""
The Frontend (UI) of the application establishiing
the layout of the dashboard.

"""

from dash import dcc, html, dash_table
import base64


#loads the company logo image to be rendered into the dashboard
image_filename = 'assets/grazioso_salvare_logo.png' 
encoded_image = base64.b64encode(open(image_filename, 'rb').read())


def get_layout(df):

    return html.Div([

    # The header of the dashboard with the logo and title
    html.Div(
        className='header-containter',
        children=[
            #Logo
            html.Img(
                src='data:image/png;base64,{}'.format(encoded_image.decode()), 
                className='header-logo'
            ),
            # Title and identifier
            html.Div([
                html.B(html.H1('CS-340 Dashboard', style={'margin': '0'})),
                html.H3("Christian Rivera", className='header-text')
            ])
        ]
    ),
    html.Hr(),
    
        

#radio buttons for rescue types
 html.Div(className='radio-container', 
          children=[
              dcc.RadioItems( 
                id='filter-type',
                options=[
                    {'label': 'Water Rescue', 'value': 'WR'},
                    {'label': 'Mountain Rescue', 'value': 'MR'},
                    {'label': 'Disaster Rescue', 'value': 'DR'},
                    {'label': 'Reset', 'value': 'All'}
                ],
                value='All', #detault
                labelClassName='radio-label'
            )
    ]),

    html.Hr(),


    #this is the interactive data table that can be 
    # filtered by the radio buttons
    dash_table.DataTable(
        id='datatable-id',
        columns=[{"name": i, "id": i, "deletable": False, "selectable": True} for i in df.columns],
        data=df.to_dict('records'),
        editable=False,
        filter_action="native",
        sort_action="native",
        sort_mode="multi",
        column_selectable=False,
        row_selectable = "single",
        row_deletable=False,
        selected_columns=[],
        selected_rows=[0],
        page_action="native",
        page_current=0,
        page_size=10
                        
    ),
    html.Br(),
    html.Hr(),


#This sets up the dashboard so that the chart and the
# geolocation chart are side-by-side
    html.Div(className='chart-map-row',
             children=[
        html.Div( #pie chart
            id='graph-id',
            className='chart-col',

            ),
        html.Div( #leaflet map
            id='map-id',
            className='chart-col',
            )
        ])
])