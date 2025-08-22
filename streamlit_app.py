"""
AgentBox - Client Research Agent Streamlit Application

A natural language interface for intelligent recruitment client research
powered by OpenAI and multi-agent orchestration.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from openai import OpenAI
import json
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="AgentBox - Client Research Agent",
    page_icon=">",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f1f8e9;
        border-left: 4px solid #4caf50;
    }
    .example-query {
        background-color: #fff3e0;
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
        cursor: pointer;
        border: 1px solid #ffb74d;
    }
    .example-query:hover {
        background-color: #ffe0b2;
    }
</style>
""", unsafe_allow_html=True)

# Sample client company data
@st.cache_data
def get_sample_data():
    """Return sample client company data for demonstration."""
    return [
        {
            "id": "1",
            "company_name": "TechStart Innovations",
            "industry": "Technology",
            "sub_industry": "Software Development",
            "company_size_category": "scaleup",
            "employee_count_range": "51-200",
            "estimated_employee_count": 120,
            "headquarters_city": "San Francisco",
            "headquarters_state": "California",
            "headquarters_country": "United States",
            "remote_work_policy": "hybrid",
            "annual_revenue_range": "$10M-$50M",
            "estimated_annual_revenue": 25000000,
            "funding_stage": "series_b",
            "bd_opportunity_score": 85,
            "growth_trajectory": "rapid_growth",
            "relationship_status": "engaged",
            "client_tier": "tier_1",
            "engagement_level": "hot",
            "hiring_velocity_score": 8,
            "salary_competitiveness_score": 7,
            "tech_stack": ["Python", "React", "AWS", "PostgreSQL"],
            "company_culture_keywords": ["fast_paced", "innovative", "data_driven"],
            "last_interaction_date": "2024-08-15",
            "annual_spend_potential": 800000,
            "current_recruitment_partners": ["GlobalRecruit", "TechTalent"],
            "preferred_agency_types": "boutique"
        },
        {
            "id": "2",
            "company_name": "DataFlow Systems",
            "industry": "Technology",
            "sub_industry": "Data Analytics",
            "company_size_category": "sme",
            "employee_count_range": "201-1000",
            "estimated_employee_count": 350,
            "headquarters_city": "Austin",
            "headquarters_state": "Texas",
            "headquarters_country": "United States",
            "remote_work_policy": "full_remote",
            "annual_revenue_range": "$50M-$200M",
            "estimated_annual_revenue": 80000000,
            "funding_stage": "series_c",
            "bd_opportunity_score": 75,
            "growth_trajectory": "growing",
            "relationship_status": "client",
            "client_tier": "tier_2",
            "engagement_level": "warm",
            "hiring_velocity_score": 6,
            "salary_competitiveness_score": 8,
            "tech_stack": ["Python", "Spark", "Kubernetes", "GCP"],
            "company_culture_keywords": ["collaborative", "work_life_balance"],
            "last_interaction_date": "2024-08-10",
            "annual_spend_potential": 1200000,
            "current_recruitment_partners": ["BigTechRecruit"],
            "preferred_agency_types": "mid_size"
        },
        {
            "id": "3",
            "company_name": "FinanceNext",
            "industry": "Financial Services",
            "sub_industry": "Fintech",
            "company_size_category": "enterprise",
            "employee_count_range": "1001-5000",
            "estimated_employee_count": 2500,
            "headquarters_city": "New York",
            "headquarters_state": "New York",
            "headquarters_country": "United States",
            "remote_work_policy": "office_only",
            "annual_revenue_range": "$200M-$1B",
            "estimated_annual_revenue": 500000000,
            "funding_stage": "ipo",
            "bd_opportunity_score": 65,
            "growth_trajectory": "stable",
            "relationship_status": "prospect",
            "client_tier": "tier_3",
            "engagement_level": "cold",
            "hiring_velocity_score": 4,
            "salary_competitiveness_score": 9,
            "tech_stack": ["Java", "Spring", "Oracle", "AWS"],
            "company_culture_keywords": ["traditional", "compliance_focused"],
            "last_interaction_date": "2024-07-01",
            "annual_spend_potential": 2000000,
            "current_recruitment_partners": ["GlobalSearch", "ExecutiveHunt", "FinanceRecruit"],
            "preferred_agency_types": "global"
        },
        {
            "id": "4",
            "company_name": "GreenTech Solutions",
            "industry": "Clean Technology",
            "sub_industry": "Renewable Energy",
            "company_size_category": "startup",
            "employee_count_range": "11-50",
            "estimated_employee_count": 35,
            "headquarters_city": "Portland",
            "headquarters_state": "Oregon",
            "headquarters_country": "United States",
            "remote_work_policy": "flexible",
            "annual_revenue_range": "$1M-$10M",
            "estimated_annual_revenue": 5000000,
            "funding_stage": "series_a",
            "bd_opportunity_score": 90,
            "growth_trajectory": "hypergrowth",
            "relationship_status": "engaged",
            "client_tier": "tier_1",
            "engagement_level": "hot",
            "hiring_velocity_score": 9,
            "salary_competitiveness_score": 6,
            "tech_stack": ["Python", "IoT", "Machine Learning", "Cloud"],
            "company_culture_keywords": ["mission_driven", "sustainable", "innovative"],
            "last_interaction_date": "2024-08-20",
            "annual_spend_potential": 300000,
            "current_recruitment_partners": ["CleanTechRecruit"],
            "preferred_agency_types": "specialist"
        }
    ]

# Initialize OpenAI client
@st.cache_resource
def init_openai_client():
    """Initialize OpenAI client with API key from secrets."""
    try:
        if "openai" in st.secrets and "api_key" in st.secrets["openai"]:
            return OpenAI(api_key=st.secrets["openai"]["api_key"])
        else:
            st.error("OpenAI API key not found in secrets. Please configure your secrets.toml file.")
            return None
    except Exception as e:
        st.error(f"Failed to initialize OpenAI client: {str(e)}")
        return None

# Generate AI response
def get_ai_response(client, user_question, company_data):
    """Generate AI response using OpenAI based on user question and company data."""
    if not client:
        return "OpenAI client not available. Please check your API key configuration."
    
    try:
        # Create context from company data
        context = f"""
        You are an AI assistant helping with client research for a recruitment agency. 
        You have access to data about the following companies:
        
        {json.dumps(company_data, indent=2)}
        
        Please answer the user's question based on this data. Be specific, helpful, and provide insights 
        that would be valuable for business development in recruitment. If asked about specific companies, 
        reference their BD opportunity scores, engagement levels, and other relevant metrics.
        """
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": context},
                {"role": "user", "content": user_question}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Error generating response: {str(e)}"

# Main app
def main():
    # Header
    st.markdown('<h1 class="main-header">> AgentBox - Client Research Agent</h1>', unsafe_allow_html=True)
    st.markdown("*Ask questions about your client portfolio using natural language*")
    
    # Initialize OpenAI client
    client = init_openai_client()
    
    # Load sample data
    companies = get_sample_data()
    df = pd.DataFrame(companies)
    
    # Sidebar
    with st.sidebar:
        st.header("=Ê Quick Actions")
        
        # Example queries
        st.subheader("=¡ Example Queries")
        example_queries = [
            "Which companies have the highest BD opportunity scores?",
            "Show me all companies in the Technology industry",
            "What companies are currently engaged with us?",
            "Which company has the highest annual spend potential?",
            "Tell me about TechStart Innovations",
            "What are the growth trajectories of our clients?",
            "Which companies use Python in their tech stack?",
            "Show companies with hot engagement levels"
        ]
        
        for query in example_queries:
            if st.button(query, key=f"example_{hash(query)}", use_container_width=True):
                st.session_state.selected_query = query
        
        st.divider()
        
        # Data overview
        st.subheader("=È Portfolio Overview")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Companies", len(companies))
            st.metric("Avg BD Score", f"{df['bd_opportunity_score'].mean():.1f}")
        
        with col2:
            st.metric("Hot Prospects", len(df[df['engagement_level'] == 'hot']))
            st.metric("Active Clients", len(df[df['relationship_status'] == 'client']))

    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Chat interface
        st.header("=¬ Ask About Your Clients")
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Handle selected query from sidebar
        if "selected_query" in st.session_state:
            user_input = st.session_state.selected_query
            del st.session_state.selected_query
        else:
            user_input = st.chat_input("Ask a question about your client portfolio...")
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Process new user input
        if user_input:
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)
            
            # Generate and display assistant response
            with st.chat_message("assistant"):
                with st.spinner("Analyzing your portfolio..."):
                    response = get_ai_response(client, user_input, companies)
                st.markdown(response)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Clear chat button
        if st.button("=Ñ Clear Chat", type="secondary"):
            st.session_state.messages = []
            st.rerun()
    
    with col2:
        # Data visualization
        st.header("=Ê Portfolio Analytics")
        
        # BD Opportunity Score Distribution
        fig_scores = px.bar(
            df, 
            x='company_name', 
            y='bd_opportunity_score',
            title="BD Opportunity Scores",
            color='bd_opportunity_score',
            color_continuous_scale='RdYlGn'
        )
        fig_scores.update_layout(
            xaxis_tickangle=-45,
            height=300,
            showlegend=False
        )
        st.plotly_chart(fig_scores, use_container_width=True)
        
        # Industry breakdown
        industry_counts = df['industry'].value_counts()
        fig_industry = px.pie(
            values=industry_counts.values,
            names=industry_counts.index,
            title="Industry Distribution"
        )
        fig_industry.update_layout(height=300)
        st.plotly_chart(fig_industry, use_container_width=True)
        
        # Engagement levels
        engagement_counts = df['engagement_level'].value_counts()
        fig_engagement = px.bar(
            x=engagement_counts.index,
            y=engagement_counts.values,
            title="Engagement Levels",
            color=engagement_counts.values,
            color_continuous_scale='viridis'
        )
        fig_engagement.update_layout(height=250, showlegend=False)
        st.plotly_chart(fig_engagement, use_container_width=True)
    
    # Data table
    st.header("=Ë Client Portfolio Details")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        industry_filter = st.selectbox(
            "Filter by Industry",
            options=["All"] + list(df['industry'].unique())
        )
    with col2:
        engagement_filter = st.selectbox(
            "Filter by Engagement",
            options=["All"] + list(df['engagement_level'].unique())
        )
    with col3:
        tier_filter = st.selectbox(
            "Filter by Tier",
            options=["All"] + list(df['client_tier'].unique())
        )
    
    # Apply filters
    filtered_df = df.copy()
    if industry_filter != "All":
        filtered_df = filtered_df[filtered_df['industry'] == industry_filter]
    if engagement_filter != "All":
        filtered_df = filtered_df[filtered_df['engagement_level'] == engagement_filter]
    if tier_filter != "All":
        filtered_df = filtered_df[filtered_df['client_tier'] == tier_filter]
    
    # Display filtered data
    display_columns = [
        'company_name', 'industry', 'bd_opportunity_score', 'relationship_status',
        'engagement_level', 'annual_spend_potential', 'hiring_velocity_score',
        'growth_trajectory', 'last_interaction_date'
    ]
    
    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )
    
    # Footer
    st.divider()
    st.markdown(
        "<div style='text-align: center; color: #666; margin-top: 2rem;'>"
        "Built with d using Streamlit and OpenAI | AgentBox Client Research Agent"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()