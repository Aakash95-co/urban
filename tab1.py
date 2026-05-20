from dash import dcc, html, Input, Output, dash_table
import pandas as pd
import plotly.express as px
from app_instance import app

# 1. Load and clean the data
df = pd.read_excel('final_mapped_output.xlsx')

df['year'] = df['year'].astype(str).str.strip()
df['Total_App_Recived'] = pd.to_numeric(df['Total_App_Recived'], errors='coerce').fillna(0)
df['keyword-merge-1.2'] = df['keyword-merge-1.2'].fillna('Unknown')

available_years = ['2023-24', '2024-25', '2025-26']

# 2. Define the Layout for Tab 1
layout1 = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'maxWidth': '1200px', 'margin': '0 auto'}, children=[

        html.H2("Yearly Category Breakdown", style={'textAlign': 'center'}),

        html.Div([
            html.Label("Select Financial Year:", style={'fontWeight': 'bold', 'fontSize': '18px'}),
            dcc.RadioItems(
                id='year-radio',
                options=[{'label': year, 'value': year} for year in available_years],
                value='2023-24',
                inline=True,
                style={'margin': '10px 0', 'fontSize': '16px'}
            )
        ], style={'textAlign': 'center', 'marginBottom': '30px'}),

        html.Div(id='total-summary-card'),

        html.Div([
            html.Div([
                html.H4("Category Breakdown & Share (Select a row for details)"),
                dash_table.DataTable(
                    id='summary-table',
                    row_selectable='single',
                    style_cell={'textAlign': 'left', 'padding': '10px'},
                    style_header={'backgroundColor': '#007bff', 'color': 'white', 'fontWeight': 'bold'},
                    style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': '#f9f9f9'}],
                    page_size=10
                )
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),

            html.Div([
                dcc.Graph(id='pie-chart')
            ], style={'width': '48%', 'display': 'inline-block', 'float': 'right'})

        ], style={'width': '100%', 'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '40px'}),

        html.Div(id='detailed-table-container')
    ])


# 3. Callbacks for Tab 1
@app.callback(
    [Output('total-summary-card', 'children'),
     Output('summary-table', 'data'),
     Output('summary-table', 'columns'),
     Output('summary-table', 'selected_rows'),
     Output('pie-chart', 'figure')],
    Input('year-radio', 'value')
)
def update_summary(selected_year):
    filtered_df = df[df['year'] == selected_year]

    if filtered_df.empty:
        return html.Div("No data for this year.", style={'color': 'red', 'textAlign': 'center'}), [], [], [], px.pie(title="No Data")

    total_received_overall = filtered_df['Total_App_Recived'].sum()
    grouped_df = filtered_df.groupby('keyword-merge-1.2', as_index=False)['Total_App_Recived'].sum()

    grouped_df['Share (%)'] = (grouped_df['Total_App_Recived'] / total_received_overall * 100).round(2) if total_received_overall > 0 else 0
    grouped_df = grouped_df.sort_values(by='Total_App_Recived', ascending=False)

    display_df = grouped_df.rename(columns={'keyword-merge-1.2': 'Merged Category', 'Total_App_Recived': 'Total Received'})

    columns = [{"name": i, "id": i} for i in display_df.columns]
    data = display_df.to_dict('records')

    fig = px.pie(
        grouped_df, names='keyword-merge-1.2', values='Total_App_Recived',
        title=f"Share of Received Apps ({selected_year})", hole=0.3
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(margin=dict(t=40, b=0, l=0, r=0))

    summary_card = html.Div([
        html.H3(f"Total Applications Received ({selected_year}): {int(total_received_overall):,}"),
    ], style={'backgroundColor': '#f4f4f4', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center', 'marginBottom': '20px', 'border': '1px solid #ddd'})

    return summary_card, data, columns, [], fig


@app.callback(
    Output('detailed-table-container', 'children'),
    [Input('summary-table', 'derived_virtual_selected_rows'),
     Input('summary-table', 'derived_virtual_data'),
     Input('year-radio', 'value')]
)
def show_detailed_breakdown(selected_rows, table_data, selected_year):
    if not selected_rows or not table_data:
        return ""

    selected_row_index = selected_rows[0]
    selected_category = table_data[selected_row_index]['Merged Category']

    detail_df = df[(df['year'] == selected_year) & (df['keyword-merge-1.2'] == selected_category)]
    detail_summary = detail_df.groupby(['db_category', 'file_name'], as_index=False)['Total_App_Recived'].sum()
    detail_summary = detail_summary.sort_values(by='Total_App_Recived', ascending=False)

    return html.Div([
        html.H3(f"Detailed Breakdown for: '{selected_category}'", style={'marginTop': '30px', 'borderTop': '2px solid #ccc', 'paddingTop': '20px'}),
        dash_table.DataTable(
            data=detail_summary.to_dict('records'),
            columns=[
                {"name": "Database Category", "id": "db_category"},
                {"name": "File Name / Source", "id": "file_name"},
                {"name": "Applications Received", "id": "Total_App_Recived"}
            ],
            style_cell={'textAlign': 'left', 'padding': '10px'},
            style_header={'backgroundColor': '#28a745', 'color': 'white', 'fontWeight': 'bold'},
            style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': '#f9f9f9'}],
            page_size=10
        )
    ])