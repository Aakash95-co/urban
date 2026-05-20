from dash import dcc, html, Input, Output, dash_table
import pandas as pd
import plotly.express as px
from app_instance import app

# 1. Load and Pre-process the Data
df = pd.read_excel('final_mapped_output.xlsx')

df['Total_App_Recived'] = pd.to_numeric(df['Total_App_Recived'], errors='coerce').fillna(0)
df['Total_App_Dispose_Out_Time'] = pd.to_numeric(df['Total_App_Dispose_Out_Time'], errors='coerce').fillna(0)
df['keyword-merge-1.2'] = df['keyword-merge-1.2'].fillna('Unknown')

global_total_received = df['Total_App_Recived'].sum()
category_recv_totals = df.groupby('keyword-merge-1.2')['Total_App_Recived'].sum().reset_index()
top_10_categories = category_recv_totals.sort_values(by='Total_App_Recived', ascending=False).head(10)
top_10_list = top_10_categories['keyword-merge-1.2'].tolist()

df_top = df[df['keyword-merge-1.2'].isin(top_10_list)].copy()

display_name_mapping = {}
for index, row in top_10_categories.iterrows():
    cat_name = row['keyword-merge-1.2']
    cat_recv = row['Total_App_Recived']
    share_pct = (cat_recv / global_total_received * 100) if global_total_received > 0 else 0
    display_name_mapping[cat_name] = f"{cat_name} ({share_pct:.1f}% of Total Recv)"

df_top['Category_Display'] = df_top['keyword-merge-1.2'].map(display_name_mapping)

tree_df = df_top.groupby(['Category_Display', 'file_name'], as_index=False).agg({
    'Total_App_Recived': 'sum',
    'Total_App_Dispose_Out_Time': 'sum'
})

fig = px.treemap(
    tree_df,
    path=[px.Constant("Top 10 Categories"), 'Category_Display', 'file_name'],
    values='Total_App_Recived',
    color='Total_App_Recived',
    color_continuous_scale='Blues',
    title="Treemap: Top 10 Categories by Received Apps (Click a block to drill down)"
)
fig.update_traces(root_color="lightgrey")
fig.update_layout(margin=dict(t=50, l=25, r=25, b=25), height=500)

# 2. Define the Layout for Tab 2
layout2 = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'maxWidth': '1000px', 'margin': '0 auto'}, children=[

        html.H2("Top 10 Received Categories & Out-of-Time Analysis", style={'textAlign': 'center'}),

        html.P("Hover over blocks to see Received volume. Click on any Category to see its File-wise Out-of-Time breakdown below.",
            style={'textAlign': 'center', 'color': '#555', 'fontStyle': 'italic'}),

        html.Div([
            dcc.Graph(id='treemap-graph', figure=fig)
        ], style={'boxShadow': '0px 4px 10px rgba(0,0,0,0.1)', 'marginBottom': '30px', 'backgroundColor': '#fff'}),

        html.Div(id='treemap-detail-container')
    ])


# 3. Callbacks for Tab 2
@app.callback(
    Output('treemap-detail-container', 'children'),
    Input('treemap-graph', 'clickData')
)
def display_click_data(clickData):
    if clickData is None:
        return html.Div("Click on a Category in the Treemap above to view file details.",
            style={'textAlign': 'center', 'padding': '30px', 'backgroundColor': '#f9f9f9', 'border': '1px dashed #ccc'})

    clicked_id = clickData['points'][0]['id']
    path_parts = clicked_id.split('/')

    if len(path_parts) < 2:
        return html.Div("Please click on a specific Category block, not the root.",
            style={'textAlign': 'center', 'padding': '20px', 'color': 'red'})

    selected_display_name = path_parts[1]
    detail_df = tree_df[tree_df['Category_Display'] == selected_display_name].copy()

    file_summary = detail_df.groupby('file_name', as_index=False)['Total_App_Dispose_Out_Time'].sum()
    category_total_out_time = file_summary['Total_App_Dispose_Out_Time'].sum()

    if category_total_out_time > 0:
        file_summary['Out_Time_Share (%)'] = (file_summary['Total_App_Dispose_Out_Time'] / category_total_out_time * 100).round(2)
    else:
        file_summary['Out_Time_Share (%)'] = 0

    file_summary = file_summary.sort_values(by='Total_App_Dispose_Out_Time', ascending=False)
    file_summary = file_summary.rename(columns={'file_name': 'File Name', 'Total_App_Dispose_Out_Time': 'Total Disposed Out-of-Time'})

    return html.Div([
        html.H3(f"Out-of-Time Breakdown for: {selected_display_name.split(' (')[0]}",
                style={'borderBottom': '2px solid #007bff', 'paddingBottom': '10px'}),

        html.P(f"Total Out-of-Time for this category: {int(category_total_out_time)}", style={'fontWeight': 'bold'}),

        dash_table.DataTable(
            data=file_summary.to_dict('records'),
            columns=[{"name": i, "id": i} for i in file_summary.columns],
            style_cell={'textAlign': 'left', 'padding': '12px'},
            style_header={'backgroundColor': '#dc3545', 'color': 'white', 'fontWeight': 'bold'},
            style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': '#fefefe'}],
            page_size=15
        )
    ], style={'padding': '20px', 'backgroundColor': '#fff', 'boxShadow': '0px 4px 10px rgba(0,0,0,0.1)', 'borderRadius': '5px'})