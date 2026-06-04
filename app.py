import streamlit as st
import pandas as pd
import random

# ตั้งค่าหน้าเว็บ Streamlit
st.set_page_config(page_title="Auto Shift Scheduler Pro", layout="wide")
st.title("📅 โปรแกรมจัดกะพนักงานอัตโนมัติ (Rojana Phase 1 & 2)")
st.write("เวอร์ชันเพิ่มรายชื่อพนักงาน และเลือกกะเริ่มต้นเองได้")

# จัดการระบบจำข้อมูลพนักงาน (Session State)
if "employees" not in st.session_state:
    st.session_state.employees = [
        {"Name": "Thanapol ThephassadinNaAyutthaya", "ID": "R26064", "Phase": "ROJANA PHASE1", "Current_Shift": "DAY"},
        {"Name": "Amornthep Panyawong", "ID": "R26020", "Phase": "ROJANA PHASE1", "Current_Shift": "DAY"},
        {"Name": "Nattakan Teemanee", "ID": "C24666", "Phase": "ROJANA PHASE1", "Current_Shift": "NIGHT"},
        {"Name": "Worachat Jitoran", "ID": "C261LA", "Phase": "ROJANA PHASE1", "Current_Shift": "NIGHT"},
        {"Name": "Chonthicha Kaeoket", "ID": "C263QW", "Phase": "ROJANA PHASE2", "Current_Shift": "DAY"},
        {"Name": "Chainarong Baikabao", "ID": "C258D0", "Phase": "ROJANA PHASE2", "Current_Shift": "DAY"},
        {"Name": "Natwipha Phudphong", "ID": "C24G72", "Phase": "ROJANA PHASE2", "Current_Shift": "NIGHT"},
        {"Name": "Khanitta Thaion", "ID": "R26242", "Phase": "ROJANA PHASE2", "Current_Shift": "NIGHT"}
    ]

st.sidebar.header("⚙️ ตั้งค่าการจัดกะ")
num_days = st.sidebar.number_input("จำนวนวันที่ต้องการจัดกะ (วัน)", min_value=1, max_value=31, value=7)
random_mode = st.sidebar.toggle("เปิดระบบสุ่มกะแบบอิสระ (Random)", value=False)

st.subheader("➕ เพิ่มพนักงานใหม่เข้าระบบ")
with st.form("add_employee_form", clear_on_submit=True):
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        new_name = st.text_input("ชื่อ-นามสกุล")
    with col2:
        new_id = st.text_input("รหัสพนักงาน (ID)")
    with col3:
        new_phase = st.selectbox("เลือกเฟส (Phase)", ["ROJANA PHASE1", "ROJANA PHASE2"])
    with col4:
        new_shift = st.selectbox("เลือกกะเริ่มต้น", ["DAY", "NIGHT"])
        
    submit_button = st.form_submit_button("➕ แอดพนักงานเข้าระบบ")
    
    if submit_button:
        if new_name and new_id:
            st.session_state.employees.append({
                "Name": new_name,
                "ID": new_id,
                "Phase": new_phase,
                "Current_Shift": new_shift
            })
            st.success(f"เพิ่มคุณ {new_name} เรียบร้อยแล้ว!")
            st.hybrid_render = True
            st.rerun()
        else:
            st.error("กรุณากรอกทั้ง ชื่อ และ รหัสพนักงาน ให้ครบถ้วน")

st.subheader("👥 รายชื่อพนักงานและการเลือกกะในระบบ")
df_editable = pd.DataFrame(st.session_state.employees)
edited_df = st.data_editor(
    df_editable,
    column_config={
        "Phase": st.column_config.SelectboxColumn("Phase", options=["ROJANA PHASE1", "ROJANA PHASE2"], required=True),
        "Current_Shift": st.column_config.SelectboxColumn("เลือกกะปัจจุบัน", options=["DAY", "NIGHT"], required=True)
    },
    num_rows="dynamic",
    use_container_width=True
)
st.session_state.employees = edited_df.to_dict('records')

def generate_schedule(emp_list, days, randomize):
    schedule_data = []
    for row in emp_list:
        if not row['Name'] or not row['ID']:
            continue
        emp_identity = f"{row['Name']} ({row['ID']})"
        phase = row['Phase']
        temp_shift = row['Current_Shift']
        
        emp_schedule = {"Employee": emp_identity, "Phase": phase}
        for day in range(1, days + 1):
            if randomize:
                temp_shift = random.choice(["DAY", "NIGHT"])
            else:
                if day > 1 and day % 4 == 0:
                    temp_shift = "NIGHT" if temp_shift == "DAY" else "DAY"
            emp_schedule[f"Day {day}"] = temp_shift
        schedule_data.append(emp_schedule)
    return pd.DataFrame(schedule_data)

st.markdown("---")
if st.button("🚀 เริ่มจัดกะอัตโนมัติ", type="primary", use_container_width=True):
    if len(st.session_state.employees) == 0:
        st.warning("กรุณาเพิ่มพนักงานในระบบอย่างน้อย 1 คนก่อนครับ")
    else:
        with st.spinner('กำลังประมวลผล...'):
            result_df = generate_schedule(st.session_state.employees, num_days, random_mode)
            for phase in ["ROJANA PHASE1", "ROJANA PHASE2"]:
                phase_df = result_df[result_df["Phase"] == phase].drop(columns=["Phase"])
                if not phase_df.empty:
                    st.write(f"### 📍 ตารางกะงานของ {phase}")
                    st.dataframe(phase_df, use_container_width=True)
            
            csv_data = result_df.to_csv(index=False).encode('utf-8-sig')
            st.success("🎉 จัดตารางกะเสร็จเรียบร้อย!")
            st.download_button(
                label="📥 ดาวน์โหลดตารางกะทั้งหมดเป็นไฟล์ Excel (CSV)",
                data=csv_data,
                file_name='rojana_auto_schedule.csv',
                mime='text/csv',
                use_container_width=True
            )
