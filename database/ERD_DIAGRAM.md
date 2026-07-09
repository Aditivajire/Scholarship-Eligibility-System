# 🎓 SCHOLARSHIP MANAGEMENT SYSTEM - ERD DOCUMENTATION

## 📊 **ENTITY RELATIONSHIP DIAGRAM (ERD)**

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                              SCHOLARSHIP MANAGEMENT SYSTEM ERD                                      │
│                                    (5 Core Tables)                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────┐                    ┌─────────────────────────────┐
│         STUDENTS            │                    │    SCHOLARSHIP_STUDENTS     │
│─────────────────────────────│                    │─────────────────────────────│
│ 🔑 id (PK)                  │◄───────────────────│ 🔗 student_id (FK)          │
│ 📝 name                     │        1:M         │ 🔑 id (PK)                  │
│ 🆔 admission_id (UNIQUE)    │                    │ 📝 name                     │
│ 🎓 roll_no (UNIQUE)         │                    │ 🎓 roll_no                  │
│ 👨 father_name              │                    │ 🆔 admission_id             │
│ 👩 mother_name              │                    │ 📚 batch                    │
│ 📞 parents_phone            │                    │ 📅 admission_year           │
│ 📧 personal_email           │                    │ 🏢 company_name             │
│ 🏷️ caste                    │                    │ 🎯 scholarship_type         │
│ 🎫 admission_type           │                    │ 💰 amount                   │
│ 💳 fees_paid                │                    │ 📅 year_awarded             │
│ 📊 marks_12th               │                    │ ⏰ year_valid_till          │
│ 📊 marks_10th               │                    │ 📋 basis                    │
│ 🎂 birth_date               │                    └─────────────────────────────┘
│ 🏘️ address_village          │
│ 🏙️ address_city             │
│ 📈 current_cgpa             │                    ┌─────────────────────────────┐
│ 💰 family_income            │                    │  SCHOLARSHIP_APPLICATIONS   │
│ 📚 batch                    │                    │─────────────────────────────│
└─────────────────────────────┘                    │ 🔗 student_id (FK)          │
              │                                    │ 🔑 id (PK)                  │
              │                                    │ 📝 name                     │
              │ 1:M                                │ 🎓 roll_no                  │
              │                                    │ 🆔 admission_id             │
              ▼                                    │ 📚 batch                    │
┌─────────────────────────────┐                    │ 📅 admission_year           │
│       EX_STUDENTS           │                    │ 🏢 company_name             │
│─────────────────────────────│                    │ 🎯 scholarship_type         │
│ 🔑 id (PK)                  │                    │ 💰 amount                   │
│ 📝 name                     │                    │ 📅 year_awarded             │
│ 🆔 admission_id             │                    │ ⏰ year_valid_till          │
│ 🎓 roll_no                  │                    │ 📋 basis                    │
│ 👨 father_name              │                    │ ⚡ status (ENUM)            │
│ 👩 mother_name              │                    │   - pending                 │
│ 📞 parents_phone            │                    │   - approved                │
│ 📧 personal_email           │                    │   - rejected                │
│ 🏷️ caste                    │                    │ 📅 applied_date             │
│ 🎫 admission_type           │                    └─────────────────────────────┘
│ 💳 fees_paid                │                                   ▲
│ 📊 marks_12th               │                                   │
│ 📊 marks_10th               │                                   │ 1:M
│ 🎂 birth_date               │                                   │
│ 🏘️ address_village          │                                   │
│ 🏙️ address_city             │    ┌─────────────────────────────┐│
│ 📈 current_cgpa             │    │   SCHOLARSHIP_STATISTICS    ││
│ 💰 family_income            │    │─────────────────────────────││
│ 📚 batch                    │    │ 🔑 id (PK)                  ││
│ 📅 year_of_leaving          │    │ 🏢 company_name             ││
│ 📝 reason_for_leaving       │    │ 👥 total_students           ││
│ ✅ had_scholarship          │    │ 💰 total_amount             ││
│ 🏢 scholarship_company      │    │ 📅 year_awarded             ││
│ 💰 scholarship_amount       │    └─────────────────────────────┘│
└─────────────────────────────┘                                   │
                                                                  │
              ┌───────────────────────────────────────────────────┘
              │
              ▼
    (Aggregated data - no direct FK)
```

## 🔗 **TABLE RELATIONSHIPS**

### **Primary Relationships:**
```
students (1) ←→ (M) scholarship_students
   │
   └─→ (1:M) scholarship_applications
   │
   └─→ (1:M) ex_students (via triggers when student leaves)
```

### **Independent Tables:**
```
scholarship_statistics (Independent - aggregated summary data)
```

## 📋 **DETAILED TABLE SPECIFICATIONS**

### **1. STUDENTS (Primary Entity)**
- **Purpose**: Main student database
- **Key Fields**: id (PK), admission_id (UNIQUE), roll_no (UNIQUE)
- **Relationships**: Referenced by scholarship_students & scholarship_applications

### **2. SCHOLARSHIP_STUDENTS (Active Scholarships)**
- **Purpose**: Current scholarship recipients
- **Key Fields**: id (PK), student_id (FK → students.id)
- **Relationship**: Many-to-One with students

### **3. SCHOLARSHIP_APPLICATIONS (Application Workflow)**
- **Purpose**: Track scholarship applications (pending/approved/rejected)
- **Key Fields**: id (PK), student_id (FK → students.id), status (ENUM)
- **Relationship**: Many-to-One with students

### **4. EX_STUDENTS (Historical Archive)**
- **Purpose**: Former students with scholarship history
- **Key Fields**: id (PK), had_scholarship, scholarship_company, scholarship_amount
- **Relationship**: Independent (populated via triggers)

### **5. SCHOLARSHIP_STATISTICS (Summary Data)**
- **Purpose**: Company-wise scholarship statistics
- **Key Fields**: id (PK), company_name, total_students, total_amount
- **Relationship**: Independent (aggregated data)

## 🔄 **DATA FLOW DIAGRAM**

```
NEW STUDENT
     ↓
[students] table
     ↓
APPLIES FOR SCHOLARSHIP
     ↓
[scholarship_applications] table
     ↓
APPLICATION APPROVED
     ↓
[scholarship_students] table
     ↓
STUDENT GRADUATES/LEAVES
     ↓
[ex_students] table (via trigger)
     ↓
STATISTICS UPDATED
     ↓
[scholarship_statistics] table
```

## 🎯 **KEY FEATURES**

### **✅ Database Design Strengths:**
1. **Normalized Structure** - No data redundancy
2. **Referential Integrity** - Proper foreign key relationships
3. **Historical Tracking** - Complete student lifecycle
4. **Application Workflow** - Status tracking for applications
5. **Statistical Summary** - Performance-optimized reporting
6. **Automated Data Movement** - Triggers handle student transitions

### **🔧 Business Logic:**
- Students can have multiple scholarship applications
- Students can receive multiple scholarships
- When students leave, their data moves to ex_students with scholarship history
- Statistics are maintained for reporting and analytics

## 📊 **CARDINALITY SUMMARY**

| **Relationship** | **Cardinality** | **Description** |
|---|---|---|
| students → scholarship_students | 1:M | One student can have multiple scholarships |
| students → scholarship_applications | 1:M | One student can apply multiple times |
| students → ex_students | 1:1 | One student becomes one ex-student record |
| scholarship_statistics | Independent | Aggregated summary data |

---

**🎓 This ERD represents a complete, professional scholarship management system suitable for educational institutions!**