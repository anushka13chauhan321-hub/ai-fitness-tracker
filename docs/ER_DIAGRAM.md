# Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ WORKOUTS : logs
    USERS ||--o{ DIETS : logs
    USERS ||--o{ WATER_INTAKES : logs
    USERS ||--o{ WEIGHT_ENTRIES : logs
    USERS ||--o{ GOALS : sets
    USERS ||--|| USER_ACCOUNTS : "extends (1:1)"
    USERS ||--o{ REMINDERS : schedules
    USERS ||--|| NOTIFICATION_SETTINGS : "configures (1:1)"
    USERS ||--o{ AUTH_TOKENS : "verify/reset"
    USERS ||--o{ AUDIT_LOGS : "acts (nullable)"

    USERS {
        int id PK
        string email UK
        string full_name
        string hashed_password
        bool is_active
        datetime created_at
    }
    USER_ACCOUNTS {
        int id PK
        int user_id FK "unique"
        bool is_admin
        bool is_verified
        string profile_picture
        string bio
        float height_cm
        int age
        string gender
        string activity_level
    }
    WORKOUTS {
        int id PK
        int user_id FK
        string exercise_name
        string category
        float calories_burned
        int duration_minutes
        date workout_date
    }
    DIETS {
        int id PK
        int user_id FK
        string meal_type
        float calories
        float protein
        float carbohydrates
        float fats
        date date
    }
    WATER_INTAKES {
        int id PK
        int user_id FK
        int glasses
        int quantity_ml
        date date
    }
    WEIGHT_ENTRIES {
        int id PK
        int user_id FK
        float weight
        float body_fat_percentage
        date date
    }
    GOALS {
        int id PK
        int user_id FK
        float target_weight
        float target_calories
        int target_water
        int target_workouts_per_week
        int target_steps
        date deadline
        string status
    }
    REMINDERS {
        int id PK
        int user_id FK
        string type
        string time
        string frequency
        string message
        bool enabled
    }
    NOTIFICATION_SETTINGS {
        int id PK
        int user_id FK "unique"
        bool workout_enabled
        bool water_enabled
        bool meal_enabled
        bool weight_enabled
        bool goal_enabled
        bool email_enabled
    }
    AUTH_TOKENS {
        int id PK
        int user_id FK
        string token UK
        string purpose
        datetime expires_at
        bool used
    }
    AUDIT_LOGS {
        int id PK
        int user_id FK "nullable"
        string action
        string detail
        string ip_address
        datetime created_at
    }
```
