import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

class CODECalculator:
    def __init__(self):
        self.results = {}
    
    def calculate_profitability(self, inputs):
        """Calculate COD e-commerce profitability"""
        try:
            # Convert percentage strings to decimals
            delivery_rate = float(inputs['delivery_rate'].strip('%')) / 100
            confirmation_rate = float(inputs['confirmation_rate'].strip('%')) / 100
            
            # Calculate key metrics
            total_leads = inputs['ad_loads']
            total_ad_cost = total_leads * inputs['cpl']
            confirmed_orders = total_leads * confirmation_rate
            delivered_orders = confirmed_orders * delivery_rate
            returned_orders = confirmed_orders - delivered_orders
            
            # Revenue calculations
            total_revenue = delivered_orders * inputs['selling_price']
            
            # Cost calculations
            total_product_cost = delivered_orders * inputs['product_cost']
            total_ad_cost = total_leads * inputs['cpl']
            total_delivery_fees = delivered_orders * inputs['delivered_fee']
            total_return_fees = returned_orders * inputs['return_fee']
            
            total_costs = (total_product_cost + total_ad_cost + 
                          total_delivery_fees + total_return_fees)
            
            # Profit calculations
            net_profit = total_revenue - total_costs
            profit_per_delivered = net_profit / delivered_orders if delivered_orders > 0 else 0
            profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0
            
            self.results = {
                'total_leads': total_leads,
                'total_ad_cost': total_ad_cost,
                'confirmed_orders': confirmed_orders,
                'delivered_orders': delivered_orders,
                'returned_orders': returned_orders,
                'total_revenue': total_revenue,
                'total_costs': total_costs,
                'net_profit': net_profit,
                'profit_per_delivered': profit_per_delivered,
                'profit_margin': profit_margin,
                'total_product_cost': total_product_cost,
                'total_delivery_fees': total_delivery_fees,
                'total_return_fees': total_return_fees
            }
            
            return self.results
            
        except Exception as e:
            st.error(f"Calculation error: {str(e)}")
            return None

def main():
    st.set_page_config(page_title="COD E-commerce Profit Calculator", layout="wide")
    
    st.title("📊 COD E-commerce Profitability Calculator")
    st.write("Predict your units sold, costs, and profits for COD e-commerce business")
    
    calculator = CODECalculator()
    
    # Create two columns for inputs
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Advertising Inputs")
        
        ad_loads = st.number_input(
            "Number of Ad Loads (Leads)", 
            min_value=1, 
            value=800,
            help="Total number of leads generated from ads"
        )
        
        cpl = st.number_input(
            "Cost Per Lead (CPL) ($)", 
            min_value=0.01, 
            value=0.7,
            step=0.1,
            help="Cost per each lead generated"
        )
        
        confirmation_rate = st.text_input(
            "Confirmation Rate (%)", 
            value="40%",
            help="Percentage of leads that confirm their order"
        )
    
    with col2:
        st.subheader("💰 Product & Delivery Inputs")
        
        product_cost = st.number_input(
            "Product Cost per Unit ($)", 
            min_value=0.01, 
            value=3.0,
            step=0.5
        )
        
        selling_price = st.number_input(
            "Selling Price per Unit ($)", 
            min_value=0.01, 
            value=23.0,
            step=1.0
        )
        
        delivery_rate = st.text_input(
            "Delivery Rate (%)", 
            value="25%",
            help="Percentage of confirmed orders that get delivered"
        )
        
        delivered_fee = st.number_input(
            "Delivery Fee per Order ($)", 
            min_value=0.0, 
            value=6.5,
            step=0.5
        )
        
        return_fee = st.number_input(
            "Return Fee per Order ($)", 
            min_value=0.0, 
            value=0.0,
            step=0.5,
            help="Carrier fee for returned orders"
        )
    
    # Calculate button
    if st.button("🚀 Calculate Profitability", type="primary"):
        inputs = {
            'ad_loads': ad_loads,
            'cpl': cpl,
            'confirmation_rate': confirmation_rate,
            'delivery_rate': delivery_rate,
            'product_cost': product_cost,
            'selling_price': selling_price,
            'delivered_fee': delivered_fee,
            'return_fee': return_fee
        }
        
        results = calculator.calculate_profitability(inputs)
        
        if results:
            # Display results in a nice layout
            st.success("✅ Calculation Completed!")
            
            # Key metrics in columns
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Total Delivered Orders", 
                    f"{results['delivered_orders']:,.0f}",
                    help="Orders successfully delivered to customers"
                )
            
            with col2:
                st.metric(
                    "Net Profit", 
                    f"${results['net_profit']:,.2f}",
                    help="Total profit after all costs"
                )
            
            with col3:
                st.metric(
                    "Profit per Delivered", 
                    f"${results['profit_per_delivered']:,.2f}",
                    help="Average profit per delivered item"
                )
            
            with col4:
                st.metric(
                    "Profit Margin", 
                    f"{results['profit_margin']:.1f}%",
                    help="Net profit as percentage of revenue"
                )
            
            # Detailed breakdown
            st.subheader("📋 Detailed Breakdown")
            
            breakdown_col1, breakdown_col2 = st.columns(2)
            
            with breakdown_col1:
                st.write("**Revenue & Orders**")
                breakdown_data = {
                    'Metric': [
                        'Total Leads',
                        'Confirmed Orders', 
                        'Delivered Orders',
                        'Returned Orders',
                        'Total Revenue'
                    ],
                    'Value': [
                        f"{results['total_leads']:,.0f}",
                        f"{results['confirmed_orders']:,.0f}",
                        f"{results['delivered_orders']:,.0f}",
                        f"{results['returned_orders']:,.0f}",
                        f"${results['total_revenue']:,.2f}"
                    ]
                }
                st.dataframe(breakdown_data, use_container_width=True)
            
            with breakdown_col2:
                st.write("**Cost Breakdown**")
                cost_data = {
                    'Cost Type': [
                        'Product Cost',
                        'Advertising Cost',
                        'Delivery Fees',
                        'Return Fees',
                        'Total Costs'
                    ],
                    'Amount': [
                        f"${results['total_product_cost']:,.2f}",
                        f"${results['total_ad_cost']:,.2f}",
                        f"${results['total_delivery_fees']:,.2f}",
                        f"${results['total_return_fees']:,.2f}",
                        f"${results['total_costs']:,.2f}"
                    ]
                }
                st.dataframe(cost_data, use_container_width=True)
            
            # Visualization
            st.subheader("📊 Profitability Visualization")
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
            
            # Pie chart for cost distribution
            cost_labels = ['Product Cost', 'Advertising', 'Delivery Fees', 'Return Fees', 'Net Profit']
            cost_values = [
                results['total_product_cost'],
                results['total_ad_cost'],
                results['total_delivery_fees'],
                results['total_return_fees'],
                max(0, results['net_profit'])
            ]
            
            # Only show positive values in pie chart
            pie_labels = []
            pie_values = []
            for label, value in zip(cost_labels, cost_values):
                if value > 0:
                    pie_labels.append(label)
                    pie_values.append(value)
            
            ax1.pie(pie_values, labels=pie_labels, autopct='%1.1f%%', startangle=90)
            ax1.set_title('Revenue Distribution')
            
            # Bar chart for key metrics
            metrics = ['Leads', 'Confirmed', 'Delivered']
            values = [results['total_leads'], results['confirmed_orders'], results['delivered_orders']]
            ax2.bar(metrics, values, color=['blue', 'orange', 'green'])
            ax2.set_title('Order Funnel')
            ax2.set_ylabel('Number of Orders')
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Profitability analysis
            st.subheader("💡 Profitability Analysis")
            
            if results['net_profit'] > 0:
                st.success(f"✅ This campaign is PROFITABLE! You'll make ${results['net_profit']:,.2f}")
                
                # Recommendations
                st.write("**Recommendations to improve profitability:**")
                if results['delivery_rate'] < 0.3:
                    st.write("• Improve delivery rate (currently low at {:.1f}%)".format(results['delivery_rate'] * 100))
                if results['profit_margin'] < 20:
                    st.write("• Consider increasing selling price or reducing product cost")
                if results['total_return_fees'] > 0:
                    st.write("• Reduce return rates to minimize return fees")
                    
            else:
                st.error(f"❌ This campaign is NOT PROFITABLE. You'll lose ${abs(results['net_profit']):,.2f}")
                st.write("**Suggestions to become profitable:**")
                st.write("• Reduce Cost Per Lead (CPL)")
                st.write("• Improve confirmation or delivery rates")
                st.write("• Negotiate lower product costs")
                st.write("• Increase selling price")

    # Instructions
    with st.expander("ℹ️ How to use this calculator"):
        st.write("""
        1. **Ad Loads**: Total number of leads from your Facebook/Instagram ads
        2. **CPL**: How much you pay for each lead (Cost Per Lead)
        3. **Confirmation Rate**: Percentage of leads that confirm their COD order
        4. **Delivery Rate**: Percentage of confirmed orders that get successfully delivered
        5. **Product Cost**: Your cost to buy the product from supplier
        6. **Selling Price**: Price you charge customers
        7. **Delivery Fee**: Cost to deliver each successful order
        8. **Return Fee**: Cost for returned/refused orders
        
        The calculator will predict your total units sold, costs, and net profit.
        """)

if __name__ == "__main__":
    main()