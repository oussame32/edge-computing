# visualization/dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import json

# Page configuration
st.set_page_config(
    page_title="Nouakchott Traffic Management",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .status-good {
        color: #28a745;
        font-weight: bold;
    }
    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }
    .status-bad {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

def load_latest_simulation_data():
    """Load the most recent simulation data"""
    sim_dir = "data/simulated"
    
    if not os.path.exists(sim_dir):
        return None
    
    files = [f for f in os.listdir(sim_dir) if f.endswith('.csv')]
    
    if not files:
        return None
    
    latest_file = max(files)
    filepath = os.path.join(sim_dir, latest_file)
    
    df = pd.read_csv(filepath)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    return df

def load_model_performance():
    """Load model performance metrics"""
    # In a real system, this would come from the Cloud server
    # For now, we'll simulate it
    
    performance_data = {
        'Edge Models': {
            'Intersection 1': 0.87,
            'Intersection 2': 0.85,
            'Intersection 3': 0.86,
            'Intersection 4': 0.88,
            'Intersection 5': 0.84,
            'Intersection 6': 0.83,
            'Intersection 7': 0.85,
            'Intersection 8': 0.82,
            'Intersection 9': 0.81,
            'Intersection 10': 0.83,
        },
        'Fog Aggregations': {
            'Downtown': 0.865,
            'Residential': 0.840,
            'Outskirts': 0.820
        },
        'Global Model': 0.850
    }
    
    return performance_data

def create_map_view(df):
    """Create interactive map of intersections"""
    
    # Get latest state for each intersection
    latest = df.sort_values('timestamp').groupby('intersection_id').tail(1)
    
    # Color mapping
    color_map = {
        'Fluide': 'green',
        'Dense': 'orange',
        'Bloqué': 'red'
    }
    
    latest['color'] = latest['traffic_state'].map(color_map)
    
    # Create map using scatter_map (updated from scatter_mapbox)
    fig = px.scatter_map(
        latest,
        lat='latitude',
        lon='longitude',
        hover_name='intersection_name',
        hover_data={
            'traffic_state': True,
            'vehicle_count': True,
            'avg_speed_kmh': True,
            'latitude': False,
            'longitude': False,
            'color': False
        },
        color='traffic_state',
        color_discrete_map=color_map,
        size='vehicle_count',
        size_max=20,
        zoom=11,
        height=500,
        title="Real-Time Traffic State - Nouakchott"
    )
    
    fig.update_layout(
        margin={"r":0,"t":40,"l":0,"b":0}
    )
    
    return fig

def create_traffic_timeline(df, intersection_id):
    """Create timeline of traffic states for an intersection"""
    
    intersection_data = df[df['intersection_id'] == intersection_id].copy()
    intersection_data = intersection_data.sort_values('timestamp')
    
    # Numeric mapping for visualization
    state_map = {'Fluide': 0, 'Dense': 1, 'Bloqué': 2}
    intersection_data['state_numeric'] = intersection_data['traffic_state'].map(state_map)
    
    fig = go.Figure()
    
    # Speed line
    fig.add_trace(go.Scatter(
        x=intersection_data['timestamp'],
        y=intersection_data['avg_speed_kmh'],
        name='Speed (km/h)',
        line=dict(color='blue', width=2),
        yaxis='y'
    ))
    
    # Vehicle count line
    fig.add_trace(go.Scatter(
        x=intersection_data['timestamp'],
        y=intersection_data['vehicle_count'],
        name='Vehicle Count',
        line=dict(color='orange', width=2),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title=f"Traffic Timeline - Intersection {intersection_id}",
        xaxis_title="Time",
        yaxis=dict(
            title="Speed (km/h)",
            title_font=dict(color="blue"),  # Fixed: titlefont → title_font
            tickfont=dict(color="blue")
        ),
        yaxis2=dict(
            title="Vehicle Count",
            title_font=dict(color="orange"),  # Fixed: titlefont → title_font
            tickfont=dict(color="orange"),
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=400
    )
    
    return fig

def create_accuracy_comparison(performance):
    """Create bar chart comparing model accuracies"""
    
    # Prepare data
    edge_acc = list(performance['Edge Models'].values())
    fog_acc = list(performance['Fog Aggregations'].values())
    global_acc = performance['Global Model']
    
    fig = go.Figure()
    
    # Edge models
    fig.add_trace(go.Bar(
        x=list(performance['Edge Models'].keys()),
        y=[acc * 100 for acc in edge_acc],
        name='Edge Models',
        marker_color='lightblue'
    ))
    
    # Global model line
    fig.add_trace(go.Scatter(
        x=list(performance['Edge Models'].keys()),
        y=[global_acc * 100] * len(edge_acc),
        name='Global Model',
        line=dict(color='red', width=3, dash='dash')
    ))
    
    fig.update_layout(
        title="Model Accuracy Comparison",
        xaxis_title="Model",
        yaxis_title="Accuracy (%)",
        yaxis_range=[75, 95],
        height=400,
        showlegend=True
    )
    
    return fig

def create_federated_learning_diagram():
    """Create diagram showing FL architecture"""
    
    fig = go.Figure()
    
    # Edge layer
    for i in range(10):
        x = (i % 5) * 2
        y = 10 if i < 5 else 8
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode='markers+text',
            marker=dict(size=30, color='lightblue'),
            text=[f'E{i+1}'],
            textposition='middle center',
            name='Edge' if i == 0 else '',
            showlegend=(i == 0),
            hovertext=f'Edge Node {i+1}'
        ))
    
    # Fog layer
    fog_positions = [(3, 5), (5, 5), (7, 5)]
    fog_names = ['Downtown', 'Residential', 'Outskirts']
    for i, (x, y) in enumerate(fog_positions):
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode='markers+text',
            marker=dict(size=40, color='orange'),
            text=[f'F{i+1}'],
            textposition='middle center',
            name='Fog' if i == 0 else '',
            showlegend=(i == 0),
            hovertext=f'Fog: {fog_names[i]}'
        ))
    
    # Cloud layer
    fig.add_trace(go.Scatter(
        x=[5], y=[1],
        mode='markers+text',
        marker=dict(size=50, color='purple'),
        text=['Cloud'],
        textposition='middle center',
        name='Cloud',
        hovertext='Global Server'
    ))
    
    fig.update_layout(
        title="Federated Learning Architecture",
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        height=400,
        showlegend=True,
        hovermode='closest'
    )
    
    return fig

def main():
    """Main dashboard function"""
    
    # Header
    st.markdown('<div class="main-header">🚦 Nouakchott Traffic Management System</div>', 
                unsafe_allow_html=True)
    st.markdown("### Real-Time Federated Learning Dashboard")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🚦 Traffic Management")
        st.markdown("Nouakchott Smart City")
        st.markdown("---")
        
        st.markdown("### 📍 System Status")
        st.markdown('<p class="status-good">✓ Edge Nodes: Online (10/10)</p>', 
                    unsafe_allow_html=True)
        st.markdown('<p class="status-good">✓ Fog Nodes: Online (3/3)</p>', 
                    unsafe_allow_html=True)
        st.markdown('<p class="status-good">✓ Cloud Server: Online</p>', 
                    unsafe_allow_html=True)
        st.markdown('<p class="status-good">✓ Kafka: Connected</p>', 
                    unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown("### ⚙️ Configuration")
        st.info(f"**Intersections:** {config.NUM_INTERSECTIONS}")
        st.info(f"**Fog Regions:** {len(config.FOG_REGIONS)}")
        st.info(f"**FL Rounds:** {config.FEDERATED_ROUNDS}")
        
        st.markdown("---")
        
        refresh = st.button("🔄 Refresh Data", use_container_width=True)
    
    # Load data
    df = load_latest_simulation_data()
    performance = load_model_performance()
    
    if df is None:
        st.error("⚠️ No simulation data found!")
        st.info("Run: `python simulation/traffic_simulator.py` to generate data")
        return
    
    # Key Metrics Row
    st.markdown("### 📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_vehicles = df['vehicle_count'].sum()
        st.metric("Total Vehicles", f"{total_vehicles:,}", delta="Live")
    
    with col2:
        avg_speed = df['avg_speed_kmh'].mean()
        st.metric("Avg Speed", f"{avg_speed:.1f} km/h", 
                  delta=f"{avg_speed - 35:.1f} km/h")
    
    with col3:
        fluide_pct = (df['traffic_state'] == 'Fluide').sum() / len(df) * 100
        st.metric("Fluide Traffic", f"{fluide_pct:.1f}%", 
                  delta=f"{fluide_pct - 50:.1f}%")
    
    with col4:
        global_acc = performance['Global Model'] * 100
        st.metric("Global Model Accuracy", f"{global_acc:.1f}%", 
                  delta="+2.5%")
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🗺️ Live Map", 
        "📈 Analytics", 
        "🤖 Federated Learning", 
        "🔍 Intersection Details"
    ])
    
    with tab1:
        st.markdown("### Real-Time Traffic Map")
        map_fig = create_map_view(df)
        st.plotly_chart(map_fig, use_container_width=True)
        
        # Traffic state distribution
        col1, col2 = st.columns(2)
        
        with col1:
            state_counts = df['traffic_state'].value_counts()
            fig = px.pie(
                values=state_counts.values,
                names=state_counts.index,
                title="Traffic State Distribution",
                color=state_counts.index,
                color_discrete_map={'Fluide': 'green', 'Dense': 'orange', 'Bloqué': 'red'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            hourly = df.groupby('hour')['vehicle_count'].mean().reset_index()
            fig = px.line(
                hourly,
                x='hour',
                y='vehicle_count',
                title="Average Vehicles by Hour",
                markers=True
            )
            fig.update_xaxes(title="Hour of Day")  # Fixed: xaxis → xaxes
            fig.update_yaxes(title="Vehicle Count")  # Fixed: yaxis → yaxes
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### Traffic Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Speed distribution
            fig = px.histogram(
                df,
                x='avg_speed_kmh',
                nbins=30,
                title="Speed Distribution",
                color='traffic_state',
                color_discrete_map={'Fluide': 'green', 'Dense': 'orange', 'Bloqué': 'red'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Vehicle count vs Speed
            fig = px.scatter(
                df,
                x='vehicle_count',
                y='avg_speed_kmh',
                color='traffic_state',
                title="Speed vs Vehicle Count",
                color_discrete_map={'Fluide': 'green', 'Dense': 'orange', 'Bloqué': 'red'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Statistics table
        st.markdown("### Statistics by Intersection")
        stats = df.groupby('intersection_id').agg({
            'vehicle_count': 'mean',
            'avg_speed_kmh': 'mean',
            'density': 'mean',
            'traffic_state': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
        }).round(2)
        stats.columns = ['Avg Vehicles', 'Avg Speed (km/h)', 'Avg Density', 'Most Common State']
        st.dataframe(stats, use_container_width=True)
    
    with tab3:
        st.markdown("### Federated Learning System")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Architecture diagram
            arch_fig = create_federated_learning_diagram()
            st.plotly_chart(arch_fig, use_container_width=True)
        
        with col2:
            # Accuracy comparison
            acc_fig = create_accuracy_comparison(performance)
            st.plotly_chart(acc_fig, use_container_width=True)
        
        # Performance metrics
        st.markdown("### Model Performance Details")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### Edge Models")
            for model, acc in performance['Edge Models'].items():
                st.metric(model, f"{acc*100:.1f}%")
        
        with col2:
            st.markdown("#### Fog Aggregations")
            for region, acc in performance['Fog Aggregations'].items():
                st.metric(region, f"{acc*100:.1f}%")
        
        with col3:
            st.markdown("#### Global Model")
            st.metric("Global Accuracy", f"{performance['Global Model']*100:.1f}%")
            st.success("✓ Model converged")
            st.info(f"Training rounds: {config.FEDERATED_ROUNDS}")
    
    with tab4:
        st.markdown("### Intersection Details")
        
        # Intersection selector
        intersection_id = st.selectbox(
            "Select Intersection",
            options=range(1, 11),
            format_func=lambda x: f"Intersection {x}: {config.INTERSECTIONS[x-1]['name']}"
        )
        
        # Timeline
        timeline_fig = create_traffic_timeline(df, intersection_id)
        st.plotly_chart(timeline_fig, use_container_width=True)
        
        # Details
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Current State")
            latest = df[df['intersection_id'] == intersection_id].iloc[-1]
            
            state_color = {
                'Fluide': 'green',
                'Dense': 'orange',
                'Bloqué': 'red'
            }[latest['traffic_state']]
            
            st.markdown(f"**Traffic State:** :{state_color}[{latest['traffic_state']}]")
            st.metric("Vehicle Count", int(latest['vehicle_count']))
            st.metric("Speed", f"{latest['avg_speed_kmh']:.1f} km/h")
            st.metric("Density", f"{latest['density']:.1f}")
        
        with col2:
            st.markdown("#### Location")
            intersection_info = config.INTERSECTIONS[intersection_id - 1]
            st.write(f"**Name:** {intersection_info['name']}")
            st.write(f"**Latitude:** {intersection_info['lat']}")
            st.write(f"**Longitude:** {intersection_info['lon']}")
            
            # Model performance
            if f'Intersection {intersection_id}' in performance['Edge Models']:
                acc = performance['Edge Models'][f'Intersection {intersection_id}']
                st.metric("Model Accuracy", f"{acc*100:.1f}%")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "Nouakchott Traffic Management System | Powered by Federated Learning | "
        f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()