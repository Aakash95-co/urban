from dash import dcc, html, Input, Output
from app_instance import app  # Import the app
import tab1  # Import the code for App 1
import tab2  # Import the code for App 2

# Define the overall layout with Tabs
app.layout = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'backgroundColor': '#f4f6f9', 'minHeight': '100vh', 'padding': '20px'},
    children=[

        html.H1("Master Municipal Dashboard", style={'textAlign': 'center', 'color': '#333'}),

        dcc.Tabs(id="tabs-navigation", value='tab-1', children=[
            dcc.Tab(label='Yearly Summary & Breakdown', value='tab-1', style={'fontWeight': 'bold'},
                    selected_style={'backgroundColor': '#007bff', 'color': 'white', 'fontWeight': 'bold'}),
            dcc.Tab(label='Top 10 Treemap & Out-of-Time', value='tab-2', style={'fontWeight': 'bold'},
                    selected_style={'backgroundColor': '#007bff', 'color': 'white', 'fontWeight': 'bold'}),
        ]),

        # This Div will hold the layout of whichever tab is currently selected
        html.Div(id='tabs-content',
                 style={'backgroundColor': 'white', 'padding': '20px', 'boxShadow': '0 4px 8px rgba(0,0,0,0.1)',
                        'marginTop': '10px'})
    ])


# Callback to switch between the tabs
@app.callback(Output('tabs-content', 'children'),
              Input('tabs-navigation', 'value'))
def render_content(tab):
    if tab == 'tab-1':
        return tab1.layout1
    elif tab == 'tab-2':
        return tab2.layout2


# Run the master app
if __name__ == '__main__':
    app.run(debug=True, port=8071, host='0.0.0.0')