"""
左键点击曲线的某点，添加时间点标记
下面的时间轴能够缩放
y轴能够选中范围缩放
双击左键，还原范围
"""

import json
import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import plotly.graph_objs as go
import pandas as pd

# 初始化 Dash 应用
app = dash.Dash(__name__)

# 应用的布局
app.layout = html.Div([
    html.Div([
        html.Label('Y 轴刻度类型：'),
        dcc.RadioItems(
            id='scale-selector',
            options=[
                {'label': '线性', 'value': 'linear'},
                {'label': '对数', 'value': 'log'}
            ],
            value='linear',
            labelStyle={'display': 'inline-block', 'margin-right': '10px'}
        )
    ], style={'padding': '10px'}),
    dcc.Graph(
        id='price-graph',
        config={'displayModeBar': True},  # 显示工具栏
    ),
    dcc.Store(id='lines-storage', data=[])  # 用于存储垂直线数据
])

# 初始化图表，包含 3 条曲线
def create_figure(lines_data=[], yaxis_type='linear'):
    fig = go.Figure()

    # 加载 2Y 数据
    data_2y = pd.read_csv('2Y-20241006-19800101.csv')
    data_2y['日期'] = pd.to_datetime(data_2y['日期'])
    fig.add_trace(go.Scatter(x=data_2y['日期'], y=data_2y['开盘'], mode='lines', name='2y',
                             line=dict(color='blue'), hovertemplate='日期: %{x}<br>收盘: %{y}'))

    # 加载 10Y 数据
    data_10y = pd.read_csv('10Y-20241006-19800101.csv')
    data_10y['日期'] = pd.to_datetime(data_10y['日期'])
    fig.add_trace(go.Scatter(x=data_10y['日期'], y=data_10y['开盘'], mode='lines', name='10y',
                             line=dict(color='green'), hovertemplate='日期: %{x}<br>开盘: %{y}'))

    # 加载纳斯达克数据
    data_nsdk = pd.read_csv('nsdk-20241114-19800318.csv')
    data_nsdk['日期'] = pd.to_datetime(data_nsdk['日期'])
    fig.add_trace(go.Scatter(x=data_nsdk['日期'], y=data_nsdk['开盘'], mode='lines', name='纳斯达克',
                             line=dict(color='red'), hovertemplate='日期: %{x}<br>开盘: %{y}'))
                             
    # 利率
    data_rate = pd.read_csv('美联储利率.csv')
    data_rate['日期'] = pd.to_datetime(data_rate['日期'], format="%Y年%m月%d日")
    fig.add_trace(go.Scatter(x=data_rate['日期'], y=data_rate['今值'], mode='lines', name='利率',
                             line=dict(color='black'), hovertemplate='日期: %{x}<br>开盘: %{y}'))
                             
    # 黄金
    data_xau = pd.read_csv('XAU_USD-20241115-19810101.csv')
    data_xau['日期'] = pd.to_datetime(data_xau['日期'])
    fig.add_trace(go.Scatter(x=data_xau['日期'], y=data_xau['开盘'], mode='lines', name='Gold',
                             line=dict(color='yellow'), hovertemplate='日期: %{x}<br>开盘: %{y}'))

    # 添加垂直黑色虚线
    for x0 in lines_data:
        fig.add_shape(
            dict(
                type="line",
                x0=x0,
                y0=0,
                x1=x0,
                y1=1,
                xref='x',
                yref='paper',
                line=dict(color='black', width=1, dash='dash')
            )
        )

    # 更新布局以改善可视化
    fig.update_layout(
        title="倒挂与衰退",
        xaxis_title="日期",
        yaxis_title="价格",
        xaxis_rangeslider_visible=True,  # 启用缩放和平移
        yaxis=dict(
            fixedrange=False,
            type=yaxis_type  # 设置 Y 轴刻度类型
        ),
        legend_title="指标",
        clickmode='event+select',  # 启用点击事件
        uirevision='constant'  # 保持缩放级别不变
    )
    return fig

# 回调函数，用于更新图表和存储垂直线数据
@app.callback(
    [Output('price-graph', 'figure'),
     Output('lines-storage', 'data')],
    [Input('price-graph', 'clickData'),
     Input('scale-selector', 'value')],
    [State('lines-storage', 'data')]
)
def update_graph(clickData, yaxis_type, lines_data):
    # 如果 lines_data 为空，初始化为列表
    if lines_data is None:
        lines_data = []

    # 如果点击了一个点，处理点击事件
    if clickData:
        point = clickData['points'][0]
        x_value = pd.to_datetime(point['x'])  # 将 x 值转换为日期格式

        # 定义一个容差，用于判断点击是否接近已有的垂直线（单位：天）
        tolerance = pd.Timedelta('5 days')

        # 检查点击位置是否接近已有的垂直线
        close_lines = [line for line in lines_data if abs(pd.to_datetime(line) - x_value) <= tolerance]

        if close_lines:
            # 如果有接近的垂直线，删除最近的一条
            closest_line = min(close_lines, key=lambda line: abs(pd.to_datetime(line) - x_value))
            lines_data.remove(closest_line)
        else:
            # 如果没有接近的垂直线，添加新的垂直线
            lines_data.append(str(x_value))

    # 创建包含更新后的垂直线的图表，传入 Y 轴刻度类型
    fig = create_figure(lines_data, yaxis_type)
    return fig, lines_data

# 运行应用
if __name__ == '__main__':
    app.run_server(debug=False)


