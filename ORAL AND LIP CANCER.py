import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# Load dataset
file_path = "ORAL CANCER.csv"
df = pd.read_csv(file_path)

# Keep only oral cancer rows
df = df[df['cause_name'] == "Lip and oral cavity cancer"]

# Initialize app
app = Dash(__name__)
server=app.server

app.layout = html.Div([
    html.H1("Oral Cancer in India - Advanced Analytical Dashboard", style={'text-align':'center'}),

    # Dropdowns
    html.Div([
        html.Label("Select Measure:"),
        dcc.Dropdown(
            id='measure',
            options=[{'label': m, 'value': m} for m in df['measure_name'].unique()],
            value='Deaths', clearable=False
        ),
    ], style={'width':'30%', 'display':'inline-block'}),

    html.Div([
        html.Label("Select Sex:"),
        dcc.Dropdown(
            id='sex',
            options=[{'label': s, 'value': s} for s in df['sex_name'].unique()],
            value='Both', clearable=False
        ),
    ], style={'width':'30%', 'display':'inline-block', 'marginLeft':20}),

    html.Div([
        html.Label("Select Metric:"),
        dcc.Dropdown(
            id='metric',
            options=[{'label': m, 'value': m} for m in df['metric_name'].unique()],
            value='Number', clearable=False
        ),
    ], style={'width':'30%', 'display':'inline-block', 'marginLeft':20}),

    # Trend chart
    dcc.Graph(id='trend_graph'),

    # Year slider
    html.Label("Select Year:"),
    dcc.Slider(
        id='year_slider',
        min=df['year'].min(),
        max=df['year'].max(),
        step=1,
        value=2019,
        marks={int(y): str(y) for y in df['year'].unique()}
    ),

    # Multi-graph layout
    html.Div([
        dcc.Graph(id='statewise_graph', style={'display':'inline-block', 'width':'48%'}),
        dcc.Graph(id='age_graph', style={'display':'inline-block', 'width':'48%'})
    ]),

    html.Div([
        dcc.Graph(id='heatmap_graph', style={'display':'inline-block', 'width':'48%'}),
        dcc.Graph(id='pie_graph', style={'display':'inline-block', 'width':'48%'})
    ]),

    dcc.Graph(id='boxplot_graph')
])

# Line trend
@app.callback(
    Output('trend_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value')]
)
def update_trend(measure, sex, metric):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['location_name'] == 'India')]
    fig = px.line(dff, x='year', y='val',
                  title=f"{measure} of Oral Cancer in India ({sex}, {metric})",
                  markers=True, color_discrete_sequence=px.colors.qualitative.Set1)
    return fig

# State-wise bar
@app.callback(
    Output('statewise_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value'),
     Input('year_slider', 'value')]
)
def update_statewise(measure, sex, metric, year):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['year'] == year) &
             (df['location_name'] != 'India')]
    fig = px.bar(dff.sort_values('val', ascending=False).head(15),
                 x='location_name', y='val',
                 title=f"Top States by {measure} in {year} ({sex}, {metric})",
                 color='val', color_continuous_scale="Viridis")
    return fig

# Age distribution
@app.callback(
    Output('age_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value'),
     Input('year_slider', 'value')]
)
def update_age(measure, sex, metric, year):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['year'] == year) &
             (df['location_name'] == 'India')]
    fig = px.bar(dff, x='age_name', y='val',
                 title=f"Age-wise {measure} of Oral Cancer in India ({year}, {sex}, {metric})",
                 labels={'age_name': 'Age Group', 'val': measure},
                 color='val', color_continuous_scale="Plasma")
    return fig

# Heatmap (States × Years)
@app.callback(
    Output('heatmap_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value')]
)
def update_heatmap(measure, sex, metric):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['location_name'] != 'India')]
    fig = px.density_heatmap(dff, x="year", y="location_name", z="val",
                             title=f"Heatmap of Oral Cancer {measure} Across States and Years ({sex}, {metric})",
                             color_continuous_scale="Magma")
    return fig

# Pie chart (Age group proportion)
@app.callback(
    Output('pie_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value'),
     Input('year_slider', 'value')]
)
def update_pie(measure, sex, metric, year):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['year'] == year) &
             (df['location_name'] == 'India')]
    fig = px.pie(dff, names='age_name', values='val',
                 title=f"Age Distribution of Oral Cancer {measure} ({year}, {sex}, {metric})",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    return fig

# Boxplot (Variation across states in selected year)
@app.callback(
    Output('boxplot_graph', 'figure'),
    [Input('measure', 'value'),
     Input('sex', 'value'),
     Input('metric', 'value'),
     Input('year_slider', 'value')]
)
def update_boxplot(measure, sex, metric, year):
    dff = df[(df['measure_name'] == measure) &
             (df['sex_name'] == sex) &
             (df['metric_name'] == metric) &
             (df['year'] == year) &
             (df['location_name'] != 'India')]
    fig = px.box(dff, y='val', points="all",
                 title=f"Distribution of Oral Cancer {measure} Across States in {year} ({sex}, {metric})")
    return fig

# Run app
if __name__ == "__main__":
    app.run(debug=True, port=8050, use_reloader=False)
