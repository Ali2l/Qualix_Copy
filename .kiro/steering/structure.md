# Project Structure & Organization

## Monorepo Layout
```
qualix/
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── main.py         # Entry point
│   │   ├── routes/         # API routes (projects, stories, testcases)
│   │   ├── models/         # Pydantic schemas
│   │   ├── services/       # Business logic (AI, validation)
│   │   └── middleware/     # Auth and role checks
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # React + Ant Design Pro frontend
│   ├── src/
│   │   ├── pages/          # Views by route and role
│   │   ├── components/     # Reusable UI elements
│   │   ├── services/       # API functions using Axios
│   │   ├── firebase.ts     # Firebase configuration
│   │   └── App.tsx         # Main routing component
│   ├── .env.example        # Environment variables template
│   └── package.json        # Frontend dependencies
│
├── .kiro/                  # Kiro configuration
│   └── steering/           # AI assistant guidance
└── README.md               # Project documentation
```

## Backend Organization

### Routes Structure
- `/projects` - Project CRUD operations
- `/user-stories` - User story management
- `/test-cases` - Test case operations
- `/generate-testcases` - AI test generation endpoint

### Models Convention
- Use Pydantic models for all request/response schemas
- Separate models by domain: `ProjectModel`, `UserStoryModel`, `TestCaseModel`
- Include validation rules and field descriptions

### Services Layer
- Business logic separated from route handlers
- AI service for test case generation
- Validation service for data integrity
- Auth service for role-based access

## Frontend Organization

### Pages Structure
- Organize by user role and functionality
- `/projects` - Project dashboard and management
- `/stories` - User story management within projects
- `/testcases` - Test case review and approval
- `/admin` - Super admin and tenant admin features

### Components Convention
- Reusable components in `/components`
- Role-based component wrappers: `RequireAuth`, `RequireRole`
- Ant Design Pro layout components for consistent UI

### Services Layer
- API client functions using Axios
- Firebase auth service
- Token management and interceptors

## Data Flow Patterns
- Frontend → API calls → Backend routes → Services → Firestore
- Role-based filtering at both frontend (UI) and backend (data) levels
- Tenant isolation enforced in all database queries
- JWT token validation on every backend request

## Naming Conventions
- **Files**: kebab-case for components, snake_case for Python
- **Variables**: camelCase in TypeScript, snake_case in Python
- **API endpoints**: RESTful naming with plural nouns
- **Database collections**: plural nouns matching API endpoints