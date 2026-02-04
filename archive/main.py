# Import necessary libraries
import pandas as pd
import plotly.graph_objs as go


fig = go.Figure()

# Load the CSV file
file_path = '2Y-20240921-19800101.csv'  # Replace with the correct file path
data_2y = pd.read_csv(file_path)
data_2y['日期'] = pd.to_datetime(data_2y['日期'])
fig.add_trace(go.Scatter(x=data_2y['日期'], y=data_2y['开盘'], mode='lines', name='2y', line=dict(color='blue'), hovertemplate='日期: %{x}<br>收盘: %{y}'))


# Load the CSV file
file_path = '10Y-20240921-19800101.csv'  # Replace with the correct file path
data_10y = pd.read_csv(file_path)
data_10y['日期'] = pd.to_datetime(data_10y['日期'])
fig.add_trace(go.Scatter(x=data_10y['日期'], y=data_10y['开盘'], mode='lines', name='10y', line=dict(color='green'), hovertemplate='日期: %{x}<br>开盘: %{y}'))


# Load the CSV file
file_path = 'nsdk-20240921-19800318.csv'  # Replace with the correct file path
data_nsdk = pd.read_csv(file_path)
data_nsdk['日期'] = pd.to_datetime(data_nsdk['日期'])
fig.add_trace(go.Scatter(x=data_nsdk['日期'], y=data_nsdk['开盘'], mode='lines', name='纳斯达克', line=dict(color='red'), hovertemplate='日期: %{x}<br>开盘: %{y}'))


# Update layout for better visualization
fig.update_layout(
    title="倒挂与衰退",
    xaxis_title="日期",
    yaxis_title="价格",
    xaxis_rangeslider_visible=True,  # To enable zooming and panning
    yaxis=dict(fixedrange=False),
    legend_title="指标",  # Title for the legend
    clickmode='event+select'  # Enable click events
)


# Define a function to update the figure with an annotation when clicked
def add_annotation(trace, points, selector):
    for point in points.point_inds:
        fig.add_annotation(
            x=trace.x[point],
            y=trace.y[point],
            text=f'Marked: {trace.x[point]}',
            showarrow=True,
            arrowhead=2,
            ax=0,
            ay=-40
        )


# Optionally, save the plot to an HTML file
html_file_path = 'multi_curve_plot.html'  # Specify the save path if needed
fig.write_html(html_file_path)
