import streamlit as st
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
import streamlit.components.v1 as components


# Page configuration
st.set_page_config(
    page_title="Credit Scoring System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for styling and animations
st.markdown("""
<style>
    /* Main container styling */
    .main {
        padding: 3rem;
    }
    
    /* Header styling */
    .header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    /* Section styling */
    .section-header {
        text-align: center;
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 8px;
        margin: 1.5rem 0 1rem 0;
        border-left: 4px solid #2a5298;
    }
    
    /* Approval result styling */
    .approval-box {
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 2rem 0;
        animation: fadeIn 0.5s;
    }
    
    .approved {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: 3px solid #4CAF50;
        box-shadow: 0 8px 16px rgba(76, 175, 80, 0.3);
    }
    
    .rejected {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border: 3px solid #f44336;
        box-shadow: 0 8px 16px rgba(244, 67, 54, 0.3);
        animation: shake 0.5s;
    }
    
    /* Probability gauge styling */
    .probability-gauge {
        margin: 1.5rem 0;
    }
    
    /* Metrics card */
    .metric-card {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-10px); }
        75% { transform: translateX(10px); }
    }
    
    /* Money falling animation */
    #money-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 9999;
        overflow: hidden;
    }

    .money {
        position: absolute;
        font-size: 2.5rem;
        animation: fall linear forwards;
        opacity: 0.9;
        top: -100px;
    }

    @keyframes fall {
        0% {
            transform: translateY(0) rotate(0deg);
            opacity: 1;
        }
        100% {
            transform: translateY(calc(100vh + 200px)) rotate(360deg);
            opacity: 0;
        }
    }
    
    /* Button styling */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        transition: transform 0.2s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

def show_money_animation():
    """Inject money falling animation from top of page"""
    import time
    unique_key = int(time.time() * 1000)  # Unique timestamp in milliseconds
    
    components.html(f"""
    <!-- Unique execution ID: {unique_key} -->
    <script>
        // Create container if it doesn't exist
        let container = window.parent.document.getElementById('money-container');
        if (!container) {{
            container = window.parent.document.createElement('div');
            container.id = 'money-container';
            container.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                pointer-events: none;
                z-index: 9999;
                overflow: hidden;
            `;
            window.parent.document.body.appendChild(container);
        }}
        
        // Clear any existing money
        container.innerHTML = '';
        
        // Add money elements
        const symbols = ['💵', '💸', '🪙', '💴', '💶', '💷'];
        for(let i=0; i<70; i++) {{
            const div = window.parent.document.createElement('div');
            div.textContent = symbols[Math.floor(Math.random() * symbols.length)];
            div.style.cssText = `
                position: absolute;
                font-size: 2.5rem;
                top: -100px;
                left: ${{Math.random() * 100}}%;
                opacity: 0.9;
                animation: fall ${{2 + Math.random() * 2}}s linear ${{Math.random() * 2.5}}s forwards;
            `;
            container.appendChild(div);
        }}
        
        // Add keyframe animation if not exists
        if (!window.parent.document.getElementById('money-fall-style')) {{
            const style = window.parent.document.createElement('style');
            style.id = 'money-fall-style';
            style.textContent = `
                @keyframes fall {{
                    0% {{ transform: translateY(0) rotate(0deg); opacity: 1; }}
                    100% {{ transform: translateY(calc(100vh + 200px)) rotate(360deg); opacity: 0; }}
                }}
            `;
            window.parent.document.head.appendChild(style);
        }}
        
        // Clean up after animation
        setTimeout(() => {{
            if (container) container.innerHTML = '';
        }}, 5000);
    </script>
    """, height=0)

# Load the model
@st.cache_resource
def load_model():
    try:
        model_path = Path('./best_credit_model.pkl')
        if not model_path.exists():
            model_path = Path('best_credit_model.pkl')
        
        if not model_path.exists():
            return None
            
        with open(model_path, 'rb') as f:
            data = pickle.load(f)
        
        # Extract the actual model from the dict
        return data['model']
        
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None

# Calculate derived features
def calculate_features(data):
    # Debt to income ratio
    data['debt_to_income_ratio'] = data['loan_amount'] / data['income']
    
    # Expense to income ratio
    data['expense_to_income_ratio'] = data['monthly_expenses'] / data['income']
    
    # Savings to income ratio
    data['savings_to_income_ratio'] = data['savings_balance'] / data['income']
    
    # Age category (based on your data: seems to be 1-4)
    if data['age'] < 30:
        data['age_category'] = 1
    elif data['age'] < 40:
        data['age_category'] = 2
    elif data['age'] < 50:
        data['age_category'] = 3
    else:
        data['age_category'] = 4
    
    # Experience level (based on employment years)
    if data['employment_years'] < 5:
        data['experience_level'] = 1
    elif data['employment_years'] < 15:
        data['experience_level'] = 2
    else:
        data['experience_level'] = 3
    
    # Calculate risk score (simplified version)
    data['risk_score'] = (
        data['debt_to_income_ratio'] * 50 +
        data['past_due'] * 10 +
        (1 / (data['savings_to_income_ratio'] + 0.1)) * 30
    )
    
    # Credit score (simplified - normally would be from credit bureau)
    base_score = 650
    score_adjustment = (
        - data['past_due'] * 20
        + (data['employment_years'] * 2)
        + (data['savings_balance'] / 100)
        - (data['debt_to_income_ratio'] * 50)
    )
    data['credit_score'] = int(max(300, min(850, base_score + score_adjustment)))
    
    return data

if 'show_animation' not in st.session_state:
    st.session_state.show_animation = False

# Main app
def main():
    # Header
    st.markdown("""
    <div class="header">
        <h1>🏦 Credit Scoring System</h1>
        <p style="font-size: 1.2rem;">Smart Credit Assessment with AI</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load model
    model = load_model()
    
    if model is None:
        st.info("📤 Please upload your 'best_credit_model.pkl' file to get started.")
        st.stop()
    
    # Create form
    with st.form("credit_form"):
        # Personal Information Section
        st.markdown('<div class="section-header"><h3>📋 Personal Information</h3></div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        
        with col1:
            age = st.slider("Age", 18, 70, 35, help="Your current age")
        
        with col2:
            gender = st.selectbox("Gender", ["Female", "Male"])
            gender_encoded = 0 if gender == "Female" else 1
        
        with col3:
            marital_status = st.selectbox(
                "Marital Status",
                ["Single", "Married", "Divorced", "Widowed"]
            )
            marital_mapping = {"Divorced": 0, "Married": 1, "Single": 2, "Widowed": 3}
            marital_status_encoded = marital_mapping[marital_status]
        
        # Education
        education = st.selectbox(
            "Education Level",
            ["High School", "Bachelor", "Master", "PhD"]
        )
        education_mapping = {"High School": 1, "Bachelor": 2, "Master": 3, "PhD": 4}
        education_encoded = education_mapping[education]
        
        # Employment & Income Section
        st.markdown('<div class="section-header"><h3>💼 Employment & Income</h3></div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            employment_years = st.number_input(
                "Years of Employment",
                min_value=0,
                max_value=40,
                value=5,
                help="Total years of work experience"
            )
        
        with col2:
            income = st.number_input(
                "Monthly Income ($)",
                min_value=1000.0,
                max_value=50000.0,
                value=7000.0,
                step=100.0,
                help="Your monthly income"
            )
        
        monthly_expenses = st.number_input(
            "Monthly Expenses ($)",
            min_value=500.0,
            max_value=20000.0,
            value=3000.0,
            step=100.0,
            help="Your average monthly expenses"
        )
        
        # Financial Details Section
        st.markdown('<div class="section-header"><h3>💰 Financial Details</h3></div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            loan_amount = st.number_input(
                "Loan Amount Requested ($)",
                min_value=1000.0,
                max_value=100000.0,
                value=15000.0,
                step=500.0,
                help="Amount of credit you're applying for"
            )
        
        with col2:
            savings_balance = st.number_input(
                "Savings Balance ($)",
                min_value=0.0,
                max_value=100000.0,
                value=10000.0,
                step=500.0,
                help="Your current savings"
            )
        
        past_due = st.number_input(
            "Past Due Payments (count)",
            min_value=0,
            max_value=10,
            value=0,
            help="Number of past due payments in the last 12 months"
        )
        
        # Location Section
        st.markdown('<div class="section-header"><h3>📍 Location</h3></div>', unsafe_allow_html=True)
        region = st.selectbox(
            "Region",
            ["Tashkent", "Samarkand", "Bukhara", "Andijan", "Namangan"]
        )
        
        # Create region encoding
        region_andijan = 1 if region == "Andijan" else 0
        region_bukhara = 1 if region == "Bukhara" else 0
        region_namangan = 1 if region == "Namangan" else 0
        region_samarkand = 1 if region == "Samarkand" else 0
        region_tashkent = 1 if region == "Tashkent" else 0
        
        # Submit button
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🎯 Predict Credit Score", use_container_width=True)
    
    # Process form submission
    if submitted:
        # Prepare input data
        input_data = {
            'age': age,
            'gender_encoded': gender_encoded,
            'education_encoded': education_encoded,
            'employment_years': employment_years,
            'income': income,
            'loan_amount': loan_amount,
            'past_due': past_due,
            'monthly_expenses': monthly_expenses,
            'savings_balance': savings_balance,
            'marital_status_encoded': marital_status_encoded,
            'region_Andijan': region_andijan,
            'region_Bukhara': region_bukhara,
            'region_Namangan': region_namangan,
            'region_Samarkand': region_samarkand,
            'region_Tashkent': region_tashkent,
        }
        
        # Calculate derived features
        input_data = calculate_features(input_data)
        
        # Create DataFrame with all features in correct order
        feature_order = [
            'age', 'gender_encoded', 'education_encoded', 'employment_years',
            'income', 'loan_amount', 'past_due', 'monthly_expenses',
            'savings_balance', 'risk_score', 'debt_to_income_ratio',
            'expense_to_income_ratio', 'savings_to_income_ratio',
            'age_category', 'experience_level', 'credit_score',
            'marital_status_encoded', 'region_Andijan', 'region_Bukhara',
            'region_Namangan', 'region_Samarkand', 'region_Tashkent'
        ]
        
        # Check if we have 'risk_level' column needed
        if 'risk_level' not in input_data:
            # Calculate risk level based on risk score
            if input_data['risk_score'] < 100:
                input_data['risk_level'] = 0  # Low risk
            elif input_data['risk_score'] < 150:
                input_data['risk_level'] = 1  # Medium risk
            else:
                input_data['risk_level'] = 2  # High risk
            
            # Add to feature order if needed
            if 'risk_level' not in feature_order:
                feature_order.insert(10, 'risk_level')
        
        df_input = pd.DataFrame([input_data])
        
        # Ensure all features are present
        for feature in feature_order:
            if feature not in df_input.columns:
                df_input[feature] = 0
        
        df_input = df_input[feature_order]
        
        # Make prediction
        try:
            prediction = model.predict(df_input)[0]
            probability = model.predict_proba(df_input)[0]
            approval_probability = probability[1] * 100  # Probability of approval (class 1)
            
            # Display results
            st.markdown("---")
            st.markdown('<h2 style="text-align: center;">📊 Credit Assessment Results</h2>', unsafe_allow_html=True)
            
            if prediction == 1:
                # APPROVED - Show money animation
                show_money_animation()
                # st.balloons()
                st.session_state.show_animation = True
                
                st.markdown(f"""
                <div class="approval-box approved">
                    <h1 style="color: white; font-size: 3rem; margin: 0;">✅ APPROVED!</h1>
                    <p style="color: white; font-size: 1.5rem; margin-top: 1rem;">
                        Congratulations! Your credit application has been approved.
                    </p>
                    <h2 style="color: #4CAF50; background: white; padding: 1rem; border-radius: 10px; margin-top: 1.5rem;">
                        Approval Probability: {approval_probability:.1f}%
                    </h2>
                </div>
                """, unsafe_allow_html=True)
            else:
                # REJECTED
                st.markdown(f"""
                <div class="approval-box rejected">
                    <h1 style="color: white; font-size: 3rem; margin: 0;">❌ NOT APPROVED</h1>
                    <p style="color: white; font-size: 1.5rem; margin-top: 1rem;">
                        We're unable to approve your application at this time.
                    </p>
                    <h2 style="color: #f44336; background: white; padding: 1rem; border-radius: 10px; margin-top: 1.5rem;">
                        Approval Probability: {approval_probability:.1f}%
                    </h2>
                </div>
                """, unsafe_allow_html=True)
            
            # Probability Gauge
            st.markdown('<div class="probability-gauge">', unsafe_allow_html=True)
            
            # Determine color based on probability
            if approval_probability >= 70:
                bar_color = "#4CAF50"
                risk_level_text = "Low Risk"
                risk_color = "green"
            elif approval_probability >= 40:
                bar_color = "#FFC107"
                risk_level_text = "Medium Risk"
                risk_color = "orange"
            else:
                bar_color = "#f44336"
                risk_level_text = "High Risk"
                risk_color = "red"
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 1.5rem; border-radius: 10px; margin: 1rem 0;">
                <h3 style="margin-top: 0;">Approval Probability</h3>
                <div style="background: #e0e0e0; border-radius: 10px; height: 30px; overflow: hidden;">
                    <div style="background: {bar_color}; width: {approval_probability}%; height: 100%; 
                                transition: width 1s ease; display: flex; align-items: center; 
                                justify-content: center; color: white; font-weight: bold;">
                        {approval_probability:.1f}%
                    </div>
                </div>
                <p style="text-align: center; margin-top: 1rem; color: {risk_color}; font-weight: bold; font-size: 1.2rem;">
                    Risk Level: {risk_level_text}
                </p>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Financial Health Metrics
            st.markdown("### 💹 Financial Health Analysis")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                dti_ratio = input_data['debt_to_income_ratio']
                dti_status = "✅ Healthy" if dti_ratio < 0.4 else "⚠️ High"
                dti_color = "green" if dti_ratio < 0.4 else "orange"
                
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%)">
                    <h4>Debt-to-Income Ratio</h4>
                    <h2 style="color: {dti_color};">{dti_ratio:.2f}</h2>
                    <p>{dti_status}</p>
                    <small>Recommended: < 0.40</small>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                eti_ratio = input_data['expense_to_income_ratio']
                eti_status = "✅ Healthy" if eti_ratio < 0.5 else "⚠️ High"
                eti_color = "green" if eti_ratio < 0.5 else "orange"
                
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%)">
                    <h4>Expense-to-Income Ratio</h4>
                    <h2 style="color: {eti_color};">{eti_ratio:.2f}</h2>
                    <p>{eti_status}</p>
                    <small>Recommended: < 0.50</small>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                sti_ratio = input_data['savings_to_income_ratio']
                sti_status = "✅ Healthy" if sti_ratio > 0.5 else "⚠️ Low"
                sti_color = "green" if sti_ratio > 0.5 else "orange"
                
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%)">
                    <h4>Savings-to-Income Ratio</h4>
                    <h2 style="color: {sti_color};">{sti_ratio:.2f}</h2>
                    <p>{sti_status}</p>
                    <small>Recommended: > 0.50</small>
                </div>
                """, unsafe_allow_html=True)
            
            # Additional Metrics
            st.markdown("### 📈 Additional Information")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Estimated Credit Score", f"{input_data['credit_score']}")
            
            with col2:
                st.metric("Risk Score", f"{input_data['risk_score']:.2f}")
            
            with col3:
                experience_labels = {1: "Entry Level", 2: "Mid Level", 3: "Senior Level"}
                st.metric("Experience Level", experience_labels.get(input_data['experience_level'], "N/A"))
            
            # Recommendations section
            if prediction == 0:
                st.markdown("### 💡 Recommendations to Improve Your Credit Profile")
                recommendations = []
                
                if input_data['debt_to_income_ratio'] > 0.4:
                    recommendations.append("• Reduce your debt-to-income ratio by paying down existing debts")
                
                if input_data['past_due'] > 0:
                    recommendations.append("• Clear any past due payments to improve your credit history")
                
                if input_data['savings_to_income_ratio'] < 0.5:
                    recommendations.append("• Build up your savings to at least 50% of your monthly income")
                
                if input_data['expense_to_income_ratio'] > 0.5:
                    recommendations.append("• Review and reduce monthly expenses where possible")
                
                if not recommendations:
                    recommendations.append("• Continue building your credit history with on-time payments")
                    recommendations.append("• Consider applying for a smaller loan amount")
                
                for rec in recommendations:
                    st.markdown(rec)
        
        except Exception as e:
            st.error(f"Error making prediction: {str(e)}")
            st.info("Please ensure the model file is compatible with the input features.")

# Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem 0;">
        <p>🏦 Credit Scoring System v1.0 | Powered by Machine Learning</p>
        <p><small>This is an automated assessment. Final decisions may require additional review.</small></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()