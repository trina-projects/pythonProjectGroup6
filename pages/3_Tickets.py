# =================================================
# TICKETS PAGE
# select visit date, book tickets and email booking receipt
# =================================================
import streamlit as st
from datetime import date

from src.validation import (
    get_day_type,
    get_ticket_prices,
    calculate_booking,
    validate_booking,
    send_ticket_receipt,
    get_admission_prices,
    calculate_family_savings
)

from src.init import show_footer

# =================================================
# PAGE STYLING
# =================================================

st.html("""
<style>
    /* page heading and subtitle */
    .ticket-heading {
        color: #142B40;
        font-size: 46px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .ticket-subtitle {
        color: #666666;
        font-size: 18px;
        margin-bottom: 30px;
    }

    /* ticket information box */
    .ticket-info {
        background-color: #E8F3F2;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 15px;
        color: #142B40;
    }

    /* ticket price display */
    .ticket-price {
        color: #142B40;
        font-size: 24px;
        font-weight: 700;
        margin: 5px 0;
    }

    /* different colours for peak and non-peak days */
    .ticket-day-peak {
        display: inline-block;
        background-color: #FCE8CD;
        color: #925B13;
        border-radius: 20px;
        padding: 6px 14px;
        font-weight: 600;
    }

    .ticket-day-nonpeak {
        display: inline-block;
        background-color: #DCEFED;
        color: #246B62;
        border-radius: 20px;
        padding: 6px 14px;
        font-weight: 600;
    }
</style>
""")

# =================================================
# PAGE HEADING
# =================================================
st.html("""
<h1 class="ticket-heading">
    Tickets & Admission
</h1>

<p class="ticket-subtitle">
    Your adventure starts here!
    Find the perfect ticket for a magical day at WonderWorld.
</p>
""")
# =================================================
# SESSION STATE INITIALISATION
# =================================================

if "ticket_adults" not in st.session_state:
    st.session_state.ticket_adults = 0

if "ticket_children" not in st.session_state:
    st.session_state.ticket_children = 0

if "ticket_families" not in st.session_state:
    st.session_state.ticket_families = 0
# =================================================
# UPDATE TICKET QUANTITY
# =================================================
#save widget values separately so switching ticket categories does not lose quantities
def update_quantity(widget_key, state_key):
    st.session_state[state_key] = st.session_state[widget_key] #copy widget quantity into saved state

# =================================================
# PAGE LAYOUT
# =================================================
left, right = st.columns([1.6, 1], gap="large") #wider selection area on the left

# =================================================
# TICKET SELECTION
# =================================================
with left:
    with st.container(border=True):
        st.subheader("📅 Select Your Visit")
        visit_date = st.date_input(
            "Visit Date",
            value=date.today(),
            min_value=date.today() #prevent selection of past dates
        )
        #retrieve admission type and prices based on selected date
        day_type = get_day_type(visit_date)
        prices = get_ticket_prices(visit_date)

        if day_type == "Peak":
            st.html("""
                <span class="ticket-day-peak">
                    Peak Day
                </span>
            """)

            st.caption("Weekend admission rates apply.")
        else:
            st.html("""
                <span class="ticket-day-nonpeak">
                    Non-Peak Day
                </span>
            """)

            st.caption("Enjoy our weekday admission rates!")

        #display reference price table
        with st.expander("View admission prices"):

            admission_prices = get_admission_prices()

            non_peak = admission_prices["Non-Peak"]
            peak = admission_prices["Peak"]

            st.markdown(f"""
                | Ticket | Non-Peak | Peak |
                |---|---:|---:|
                | Adult | S${non_peak["adult"]:.2f} | S${peak["adult"]:.2f} |
                | Child | S${non_peak["child"]:.2f} | S${peak["child"]:.2f} |
                | Family Bundle | S${non_peak["family"]:.2f} | S${peak["family"]:.2f} |
            """)

            st.caption("Non-Peak: Monday - Friday. Peak: Saturday - Sunday.")
        
        st.divider()
        
        st.subheader("🎫 Select Your Tickets")
        #switch between standard tickets and family bundles
        ticket_type = st.radio(
            "Ticket Category",
            ["Standard Admission", "Family Bundle"],
            horizontal=True,
            label_visibility="collapsed"
        )

        # STANDARD ADMISSION
        if ticket_type == "Standard Admission":
            st.html("""
                <div class="ticket-info">
                    <b>Standard One-Day Admission</b>
                    <p>
                        Enjoy a full day of adventure with
                        access to WonderWorld attractions
                        and entertainment.
                    </p>
                </div>
            """)

            # ADULT TICKETS
            adult_col, adult_quantity = st.columns([3, 1.3])

            with adult_col:
                st.markdown("**Adult Ticket**")
                st.caption("Ages 13 and above")
                st.html(f'<div class="ticket-price">S${prices["adult"]:.2f}</div>')
                st.caption("Per person")
        
            with adult_quantity:
                st.number_input(
                    "Adults",
                    min_value=0,
                    max_value=20,
                    value=st.session_state.ticket_adults, #restore saved quantity
                    step=1,
                    key="adult_quantity_widget",
                    on_change=update_quantity, #save quantity whenever input changes
                    args=(
                        "adult_quantity_widget", #widget key
                        "ticket_adults" #saved state key
                    )
                )

            st.divider()

            # CHILD TICKETS
            child_col, child_quantity = st.columns([3, 1.3])

            with child_col:
                st.markdown("**Child Ticket**")
                st.caption("Ages 4 - 12")
                st.html(f'<div class="ticket-price">S${prices["child"]:.2f}</div>')
                st.caption("Per person")

            with child_quantity:
                st.number_input(
                    "Children",
                    min_value=0,
                    max_value=20,
                    value=st.session_state.ticket_children,
                    step=1,
                    key="child_quantity_widget",
                    on_change=update_quantity, #save quantity whenever input changes
                    args=(
                        "child_quantity_widget",
                        "ticket_children"
                    )
                )


        # FAMILY BUNDLE
        elif ticket_type == "Family Bundle":
            #retrieve savings per family bundle from controller
            savings = calculate_family_savings(prices)

            st.html("""
                <div class="ticket-info">
                    <b>Family Adventure Bundle</b>
                    <p>
                        Create unforgettable memories
                        with the entire family!
                    </p>
                    Includes:
                    <ul>
                        <li>2 Adult Tickets</li>
                        <li>2 Child Tickets</li>
                        <li>Full-day park admission</li>
                    </ul>
                </div>
            """)

            family_col, family_quantity = st.columns([3, 1.3])

            with family_col:
                st.markdown("**Family Adventure Bundle**")
                st.html(f'<div class="ticket-price">S${prices["family"]:.2f}</div>')
                st.caption("Per family of four")
                st.success(f"Save S${savings:.2f} per bundle!")

            with family_quantity:
                st.number_input(
                    "Bundles",
                    min_value=0,
                    max_value=10,
                    value=st.session_state.ticket_families,
                    step=1,
                    key="family_quantity_widget",
                    on_change=update_quantity, #save quantity whenever input changes
                    args=(
                        "family_quantity_widget",
                        "ticket_families"
                    )
                )

        st.divider()

        with st.expander("Terms & Conditions"):
            st.markdown("""
                - Tickets are valid for the selected visit date.
                - Children aged 4 - 12 require a child ticket.
                - Children below 4 enjoy complimentary admission.
                - Children must be accompanied by an adult.
                - Family bundles include 2 adults and 2 children.
                - All bookings are simulated for demonstration purposes.
            """)
# =================================================
# END OF TICKET SELECTION
# =================================================

# =================================================
# BOOKING SUMMARY
# =================================================
#retrieve all saved quantities, including the other ticket category
adults = st.session_state.ticket_adults
children = st.session_state.ticket_children
families = st.session_state.ticket_families

#pass details to calculate_booking function in validation.py
booking = calculate_booking(adults,children,families,visit_date)

with right:
    with st.container(border=True):
        st.subheader("Booking Summary")
        st.markdown("**Visit Date**")
        st.write(visit_date.strftime("%d %B %Y")) #e.g. 27 November 2026
        st.caption(f"{booking['day_type']} Admission")

        st.divider()

        # ADULT TICKET SUBTOTAL
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"Adult Tickets x {adults}")
        with col2:
            st.write(f"S${booking['adult_total']:.2f}")

        # CHILD TICKET SUBTOTAL
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"Child Tickets x {children}")
        with col2:
            st.write(f"S${booking['child_total']:.2f}")

        # FAMILY BUNDLE SUBTOTAL
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"Family Bundles x {families}")
        with col2:
            st.write(f"S${booking['family_total']:.2f}")

        st.divider()

        st.write(f"**Total Ticketed Visitors:** {booking['total_visitors']}")
        st.caption(f"{booking['total_adults']} adults • {booking['total_children']} children")

        if booking["family_savings"] > 0: #only display savings if applicable
            st.success(f"You're saving S${booking['family_savings']:.2f}!")

        st.markdown("### Total Amount")
        st.title(f"S${booking['total']:.2f}")

        st.divider()

        # EMAIL RECEIPT
        st.markdown("#### ✉︎ Email Your Receipt")
        receipt_email = st.text_input("Email Address",placeholder="you@example.com",key="ticket_receipt_email")

        if st.button("Confirm Booking",type="primary",use_container_width=True):
            #returns a boolean and a validation message
            valid, message = validate_booking(adults,children,families,visit_date,receipt_email)

            if not valid: #display warning if booking is invalid
                st.warning(message)
            else:
                try:
                    with st.spinner("Sending your receipt..."): #loading indicator

                        send_ticket_receipt(
                            recipient=receipt_email.strip(), #remove surrounding spaces
                            visit_date=visit_date,
                            adults=adults,
                            children=children,
                            families=families,
                            booking=booking
                        )

                    st.success("Booking receipt emailed successfully!")

                except Exception: #prevent email errors from crashing the page
                    st.error(
                        "Unable to send your receipt. "
                        "Please try again."
                    )

        # CLEAR SELECTION
        if st.button("Clear Selection", use_container_width=True):
            #reset saved ticket quantities
            st.session_state.ticket_adults = 0
            st.session_state.ticket_children = 0
            st.session_state.ticket_families = 0

            #remove widget values so inputs also reset to zero
            for key in [
                "adult_quantity_widget",
                "child_quantity_widget",
                "family_quantity_widget"
            ]:
                if key in st.session_state:
                    del st.session_state[key] #delete only if widget exists

            st.rerun() #refresh booking summary and inputs
# =================================================
# END OF BOOKING SUMMARY
# =================================================

# =================================================
# FOOTER
# =================================================
#shared footer imported from src/init.py
show_footer()
