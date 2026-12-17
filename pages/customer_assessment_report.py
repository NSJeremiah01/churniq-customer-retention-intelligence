
import streamlit as st
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)



# Page Configuration





# Page Header

st.title("📄 Customer Assessment Report")

st.write(
    """
    Generate a professional PDF report containing the
    customer's churn prediction, risk classification,
    profile and recommended retention actions.
    """
)

st.divider()



# Retrieve Customer Assessment

assessment = st.session_state.get(
    "quick_churn_assessment"
)

if assessment is None:

    st.info(
        "No customer assessment is available. "
        "Please generate a prediction using "
        "Quick Churn Prediction first."
    )

    st.stop()



# Retrieve Customer Information


tenure = assessment["tenure"]
contract = assessment["contract"]
monthly_charges = assessment["monthly_charges"]
annual_charges = assessment["annual_charges"]

churn_probability = assessment["churn_probability"]
prediction = assessment["prediction"]
status = assessment["status"]
risk_level = assessment["risk_level"]

probability_percentage = churn_probability * 100



# Generate Retention Recommendations


recommendations = []

if risk_level == "High Risk":

    recommendations.extend([
        (
            "Prioritise Customer Engagement",
            "Contact the customer to understand their "
            "experience and reasons they may be considering leaving."
        ),
        (
            "Review Service Satisfaction",
            "Investigate possible service quality, billing "
            "or support concerns before proposing a retention offer."
        )
    ])

    if contract == "Month-to-month":

        recommendations.append((
            "Consider a Contract Incentive",
            "Explain the benefits of longer-term contracts "
            "and consider an appropriate incentive if the "
            "customer is interested."
        ))

    elif contract == "One year":

        recommendations.append((
            "Address Renewal Concerns",
            "Discuss the customer's experience and identify "
            "concerns that could affect contract renewal."
        ))

    else:

        recommendations.append((
            "Review Long-Term Customer Experience",
            "Investigate unresolved service or billing issues "
            "and reinforce the value of the existing subscription."
        ))


elif risk_level == "Medium Risk":

    recommendations.extend([
        (
            "Monitor Customer Satisfaction",
            "Maintain regular communication and identify "
            "any emerging concerns."
        ),
        (
            "Highlight Customer Benefits",
            "Remind the customer of relevant services, "
            "features and benefits included in their plan."
        )
    ])

    if contract == "Month-to-month":

        recommendations.append((
            "Explain Longer-Term Contract Benefits",
            "Present suitable annual contract options and "
            "explain any available pricing benefits."
        ))

    else:

        recommendations.append((
            "Encourage Continued Engagement",
            "Review the customer's subscription and identify "
            "opportunities to improve their experience."
        ))


else:

    recommendations.extend([
        (
            "Maintain Service Quality",
            "Continue providing reliable service and "
            "responsive customer support."
        ),
        (
            "Encourage Customer Loyalty",
            "Consider suitable loyalty benefits and "
            "opportunities to strengthen the relationship."
        ),
        (
            "Monitor Customer Experience",
            "Continue monitoring customer feedback and "
            "address concerns when they arise."
        )
    ])



# Report Generation Fuction

def generate_customer_report():

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            leading=28,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#166534"),
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#166534"),
            spaceBefore=14,
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallText",
            parent=styles["Normal"],
            fontSize=9,
            leading=13
        )
    )

    styles.add(
        ParagraphStyle(
            name="RecommendationTitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#166534"),
            spaceAfter=3
        )
    )

    story = []

    generated_date = datetime.now().strftime(
        "%d %B %Y, %H:%M"
    )

    
    # Report Header
    

    story.append(
        Paragraph(
            "ChurnIQ",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "CUSTOMER CHURN ASSESSMENT REPORT",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f"Generated: {generated_date}",
            styles["SmallText"]
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#16A34A")
        )
    )

    
    # Customer Profile
    

    story.append(
        Paragraph(
            "1. Customer Profile",
            styles["SectionHeading"]
        )
    )

    profile_data = [
        ["Customer Attribute", "Value"],
        ["Customer Tenure", f"{tenure} months"],
        ["Contract Type", escape(str(contract))],
        ["Monthly Charges", f"${monthly_charges:,.2f}"],
        ["Estimated Annual Charges", f"${annual_charges:,.2f}"]
    ]

    profile_table = Table(
        profile_data,
        colWidths=[75 * mm, 85 * mm]
    )

    profile_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#166534")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F8FAFC")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(profile_table)

    
    # Prediction Results
    
    story.append(
        Paragraph(
            "2. Churn Prediction Results",
            styles["SectionHeading"]
        )
    )

    result_data = [
        ["Prediction Attribute", "Result"],
        ["Churn Probability", f"{probability_percentage:.2f}%"],
        ["Prediction Outcome", escape(str(status))],
        ["Risk Classification", escape(str(risk_level))]
    ]

    result_table = Table(
        result_data,
        colWidths=[75 * mm, 85 * mm]
    )

    risk_colors = {
        "Low Risk": colors.HexColor("#DCFCE7"),
        "Medium Risk": colors.HexColor("#FEF3C7"),
        "High Risk": colors.HexColor("#FEE2E2")
    }

    result_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#166534")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F8FAFC")),
            ("BACKGROUND", (1, 3), (1, 3),
             risk_colors.get(risk_level, colors.white)),
            ("FONTNAME", (1, 3), (1, 3), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(result_table)

    
    # Retention Recommendations
   

    story.append(
        Paragraph(
            "3. Recommended Retention Actions",
            styles["SectionHeading"]
        )
    )

    story.append(
        Paragraph(
            "The following actions are suggested based on "
            "the customer's predicted risk level and contract type.",
            styles["SmallText"]
        )
    )

    story.append(Spacer(1, 8))

    for index, (title, description) in enumerate(
        recommendations,
        start=1
    ):

        story.append(
            Paragraph(
                f"{index}. {escape(title)}",
                styles["RecommendationTitle"]
            )
        )

        story.append(
            Paragraph(
                escape(description),
                styles["SmallText"]
            )
        )

        story.append(Spacer(1, 8))

   
    # Model Interpretation
    

    story.append(
        Paragraph(
            "4. Understanding This Assessment",
            styles["SectionHeading"]
        )
    )

    explanation = (
        f"The model estimates a {probability_percentage:.2f}% "
        f"probability that this customer will churn. "
        f"The application classifies the customer as "
        f"{escape(risk_level)}."
    )

    story.append(
        Paragraph(
            explanation,
            styles["SmallText"]
        )
    )

    story.append(Spacer(1, 8))

    disclaimer = (
        "Disclaimer: This report contains a machine-learning "
        "prediction, not a guarantee of future customer behaviour. "
        "The risk classification uses application thresholds: "
        "Low Risk below 30%, Medium Risk from 30% to below 60%, "
        "and High Risk at 60% or above. Retention recommendations "
        "are rule-based suggestions and should be considered "
        "alongside actual customer feedback and business context."
    )

    story.append(
        Paragraph(
            escape(disclaimer),
            styles["SmallText"]
        )
    )

    
    # PDF Footer
    

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            20 * mm,
            12 * mm,
            "ChurnIQ | Customer Retention Intelligence"
        )

        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()



# Report Preeview

st.subheader("Assessment Report Preview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Customer",
        f"{tenure} Months"
    )

with col2:
    st.metric(
        "Churn Probability",
        f"{probability_percentage:.2f}%"
    )

with col3:
    st.metric(
        "Risk Classification",
        risk_level
    )

st.write(
    f"This report will contain {len(recommendations)} "
    "recommended retention actions."
)

st.divider()



# Download PDF



# --------------------------------------------------
# GENERATE AND DOWNLOAD PDF
# --------------------------------------------------

if st.button(
    "Generate Customer Assessment PDF",
    width="stretch"
):

    try:
        st.session_state["customer_assessment_pdf"] = (
            generate_customer_report()
        )

        st.success("PDF report generated successfully.")

    except Exception as e:
        st.error(f"Unable to generate PDF report: {e}")


if "customer_assessment_pdf" in st.session_state:

    st.download_button(
        label="📥 Download Customer Assessment (PDF)",
        data=st.session_state["customer_assessment_pdf"],
        file_name="ChurnIQ_Customer_Assessment.pdf",
        mime="application/pdf",
        width="stretch"
    )
