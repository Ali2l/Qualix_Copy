# Tenant Dashboard Enhancement - Implementation Plan

## 🎯 Overview
Complete redesign of tenant dashboard with data-driven metrics, interactive charts, Health Score, Activity Feed, and Smart Alerts based on database analysis.

**Target Audience:** Tenant users (project_manager, qa_engineer, etc.)  
**NOT visible to:** super_admin (they have separate admin dashboard)

---

## 📊 **Approved Features**

### **8 New KPI Cards**
1. Total Projects (3)
2. Active User Stories (22)
3. Generated Test Cases (50)
4. Validation Progress (42%)
5. High Priority Tests (25)
6. AI Generation Success (100%)
7. Project Summaries (2)
8. Avg AI Confidence (83.5%)

### **5 New Charts**
1. Test Case Type Distribution (Pie)
2. Test Case Priority Breakdown (Horizontal Bar)
3. Validation Status (Donut with center text)
4. Test Generation Timeline (Line - 30 days)
5. AI Model Performance (Grouped Bar)

### **Additional Features**
- ✅ Health Score Card
- ✅ Recent Activity Feed
- ✅ Smart Alerts Section

---

## 🔧 **Backend Implementation**

### **File: `mongodb_dashboard_service.py`**

#### New Methods to Add:

```python
async def get_enhanced_dashboard_stats(
    self,
    request: Request,
    project_id: Optional[str] = None,
    release_id: Optional[str] = None
) -> Dict[str, Any]:
    """Get enhanced dashboard statistics with new metrics."""
    
    # Returns:
    # {
    #   "totalProjects": 3,
    #   "activeUserStories": 22,
    #   "generatedTestCases": 50,
    #   "validationProgress": 42.0,
    #   "highPriorityTests": 25,
    #   "aiGenerationSuccess": 100.0,
    #   "projectSummaries": 2,
    #   "avgAIConfidence": 83.5
    # }

async def get_test_case_type_distribution(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get test case distribution by type."""
    
    # Returns:
    # [
    #   {"name": "Functional", "value": 22, "percentage": 44},
    #   {"name": "Boundary", "value": 10, "percentage": 20},
    #   {"name": "Error", "value": 8, "percentage": 16},
    #   {"name": "Mixed", "value": 10, "percentage": 20}
    # ]

async def get_test_case_priority_breakdown(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get test case distribution by priority."""
    
    # Returns:
    # [
    #   {"priority": "High", "count": 25, "color": "#ff4d4f"},
    #   {"priority": "Medium", "count": 20, "color": "#faad14"},
    #   {"priority": "Low", "count": 5, "color": "#52c41a"}
    # ]

async def get_validation_status_chart(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> Dict[str, Any]:
    """Get validation status with pending count."""
    
    # Returns:
    # {
    #   "data": [
    #     {"name": "Validated", "value": 42, "count": 21, "color": "#52c41a"},
    #     {"name": "Pending", "value": 56, "count": 28, "color": "#faad14"},
    #     {"name": "Invalid", "value": 2, "count": 1, "color": "#ff4d4f"}
    #   ],
    #   "centerText": "28 Pending"
    # }

async def get_generation_timeline(
    self,
    request: Request,
    days: int = 30,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get test case generation timeline."""
    
    # Returns:
    # [
    #   {"date": "2025-10-01", "count": 5},
    #   {"date": "2025-10-02", "count": 8},
    #   ...
    # ]

async def get_ai_model_performance(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get AI model performance metrics."""
    
    # Returns:
    # [
    #   {
    #     "model": "Gemma 3 1B",
    #     "jobs": 9,
    #     "avgTime": 17.0,
    #     "successRate": 100.0
    #   },
    #   ...
    # ]

async def get_health_score(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> Dict[str, Any]:
    """Calculate overall project health score."""
    
    # Returns:
    # {
    #   "overall": 78,
    #   "breakdown": {
    #     "testCoverage": 85,
    #     "validationRate": 42,
    #     "aiConfidence": 83.5,
    #     "testQuality": 98
    #   }
    # }

async def get_recent_activity(
    self,
    request: Request,
    limit: int = 10,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get recent activity feed."""
    
    # Returns:
    # [
    #   {
    #     "type": "test_generation",
    #     "message": "6 test cases generated for SCRUM-13",
    #     "timestamp": "2025-10-07T10:30:00Z",
    #     "icon": "check-circle",
    #     "color": "success"
    #   },
    #   ...
    # ]

async def get_smart_alerts(
    self,
    request: Request,
    project_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get smart alerts and recommendations."""
    
    # Returns:
    # [
    #   {
    #     "type": "warning",
    #     "message": "28 test cases need validation",
    #     "action": "Validate Now",
    #     "actionLink": "/test-cases?status=not_validated",
    #     "priority": "high"
    #   },
    #   {
    #     "type": "info",
    #     "message": "Consider generating tests for 12 uncovered stories",
    #     "action": "Generate Tests",
    #     "actionLink": "/user-stories?no_tests=true",
    #     "priority": "medium"
    #   },
    #   {
    #     "type": "success",
    #     "message": "All AI generation jobs completed successfully",
    #     "action": null,
    #     "actionLink": null,
    #     "priority": "low"
    #   }
    # ]
```

---

## 🌐 **Backend API Routes**

### **File: `dashboard.py` or create new `tenant_dashboard_api.py`**

```python
@router.get("/dashboard/enhanced-stats")
async def get_enhanced_stats(
    request: Request,
    project_id: Optional[str] = Query(None),
    release_id: Optional[str] = Query(None)
):
    """Get enhanced dashboard statistics."""
    service = MongoDBDashboardService()
    stats = await service.get_enhanced_dashboard_stats(request, project_id, release_id)
    return stats

@router.get("/dashboard/charts/type-distribution")
async def get_type_distribution(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get test case type distribution."""
    service = MongoDBDashboardService()
    data = await service.get_test_case_type_distribution(request, project_id)
    return {"data": data}

@router.get("/dashboard/charts/priority-breakdown")
async def get_priority_breakdown(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get test case priority breakdown."""
    service = MongoDBDashboardService()
    data = await service.get_test_case_priority_breakdown(request, project_id)
    return {"data": data}

@router.get("/dashboard/charts/validation-status")
async def get_validation_status(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get validation status chart."""
    service = MongoDBDashboardService()
    data = await service.get_validation_status_chart(request, project_id)
    return data

@router.get("/dashboard/charts/generation-timeline")
async def get_generation_timeline(
    request: Request,
    days: int = Query(30),
    project_id: Optional[str] = Query(None)
):
    """Get generation timeline."""
    service = MongoDBDashboardService()
    data = await service.get_generation_timeline(request, days, project_id)
    return {"data": data}

@router.get("/dashboard/charts/model-performance")
async def get_model_performance(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get AI model performance."""
    service = MongoDBDashboardService()
    data = await service.get_ai_model_performance(request, project_id)
    return {"data": data}

@router.get("/dashboard/health-score")
async def get_health_score(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get project health score."""
    service = MongoDBDashboardService()
    data = await service.get_health_score(request, project_id)
    return data

@router.get("/dashboard/recent-activity")
async def get_recent_activity(
    request: Request,
    limit: int = Query(10),
    project_id: Optional[str] = Query(None)
):
    """Get recent activity feed."""
    service = MongoDBDashboardService()
    data = await service.get_recent_activity(request, limit, project_id)
    return {"data": data}

@router.get("/dashboard/smart-alerts")
async def get_smart_alerts(
    request: Request,
    project_id: Optional[str] = Query(None)
):
    """Get smart alerts."""
    service = MongoDBDashboardService()
    data = await service.get_smart_alerts(request, project_id)
    return {"data": data}
```

---

## 💻 **Frontend Implementation**

### **File: `services/dashboard.ts`**

#### New Interfaces:

```typescript
export interface EnhancedDashboardStats {
  totalProjects: number;
  activeUserStories: number;
  generatedTestCases: number;
  validationProgress: number;
  highPriorityTests: number;
  aiGenerationSuccess: number;
  projectSummaries: number;
  avgAIConfidence: number;
}

export interface TestCaseTypeData {
  name: string;
  value: number;
  percentage: number;
}

export interface PriorityBreakdownData {
  priority: string;
  count: number;
  color: string;
}

export interface ValidationStatusData {
  data: Array<{
    name: string;
    value: number;
    count: number;
    color: string;
  }>;
  centerText: string;
}

export interface TimelineData {
  date: string;
  count: number;
}

export interface ModelPerformanceData {
  model: string;
  jobs: number;
  avgTime: number;
  successRate: number;
}

export interface HealthScore {
  overall: number;
  breakdown: {
    testCoverage: number;
    validationRate: number;
    aiConfidence: number;
    testQuality: number;
  };
}

export interface ActivityItem {
  type: string;
  message: string;
  timestamp: string;
  icon: string;
  color: string;
}

export interface SmartAlert {
  type: 'warning' | 'info' | 'success' | 'error';
  message: string;
  action: string | null;
  actionLink: string | null;
  priority: 'high' | 'medium' | 'low';
}
```

#### New Service Methods:

```typescript
export const dashboardService = {
  // ... existing methods ...
  
  async getEnhancedStats(projectId?: string, releaseId?: string): Promise<EnhancedDashboardStats> {
    const params = new URLSearchParams();
    if (projectId && projectId !== 'all') params.append('project_id', projectId);
    if (releaseId && releaseId !== 'all') params.append('release_id', releaseId);
    
    const response = await apiClient.get(`/api/v1/dashboard/enhanced-stats?${params}`);
    return response.data;
  },
  
  async getTypeDistribution(projectId?: string): Promise<TestCaseTypeData[]> {
    const params = new URLSearchParams();
    if (projectId && projectId !== 'all') params.append('project_id', projectId);
    
    const response = await apiClient.get(`/api/v1/dashboard/charts/type-distribution?${params}`);
    return response.data.data;
  },
  
  // ... more methods for other endpoints ...
};
```

---

## 🎨 **Frontend Dashboard Page**

### **File: `pages/dashboard/DashboardPage.tsx`**

Key sections to implement:

```typescript
// 1. State Management
const [enhancedStats, setEnhancedStats] = useState<EnhancedDashboardStats | null>(null);
const [typeDistribution, setTypeDistribution] = useState<TestCaseTypeData[]>([]);
const [priorityBreakdown, setPriorityBreakdown] = useState<PriorityBreakdownData[]>([]);
const [validationStatus, setValidationStatus] = useState<ValidationStatusData | null>(null);
const [timeline, setTimeline] = useState<TimelineData[]>([]);
const [modelPerformance, setModelPerformance] = useState<ModelPerformanceData[]>([]);
const [healthScore, setHealthScore] = useState<HealthScore | null>(null);
const [recentActivity, setRecentActivity] = useState<ActivityItem[]>([]);
const [smartAlerts, setSmartAlerts] = useState<SmartAlert[]>([]);

// 2. Data Fetching
useEffect(() => {
  const fetchAllData = async () => {
    setLoading(true);
    try {
      const [stats, types, priorities, validation, time, models, health, activity, alerts] = await Promise.all([
        dashboardService.getEnhancedStats(selectedProject, selectedRelease),
        dashboardService.getTypeDistribution(selectedProject),
        dashboardService.getPriorityBreakdown(selectedProject),
        dashboardService.getValidationStatus(selectedProject),
        dashboardService.getGenerationTimeline(30, selectedProject),
        dashboardService.getModelPerformance(selectedProject),
        dashboardService.getHealthScore(selectedProject),
        dashboardService.getRecentActivity(10, selectedProject),
        dashboardService.getSmartAlerts(selectedProject)
      ]);
      
      // Set all state
      setEnhancedStats(stats);
      // ... etc
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };
  
  fetchAllData();
}, [selectedProject, selectedRelease]);

// 3. JSX Structure
return (
  <PageContainer>
    {/* Smart Alerts at Top */}
    <SmartAlertsSection alerts={smartAlerts} />
    
    {/* 8 KPI Cards */}
    <Row gutter={[16, 16]}>
      <Col xs={12} sm={12} md={6}><KPICard /></Col>
      // ... 8 cards
    </Row>
    
    {/* Health Score Card */}
    <HealthScoreCard score={healthScore} />
    
    {/* Charts Row 1 */}
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={12}><TypeDistributionChart /></Col>
      <Col xs={24} lg={12}><PriorityBreakdownChart /></Col>
    </Row>
    
    {/* Charts Row 2 */}
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={12}><ValidationStatusChart /></Col>
      <Col xs={24} lg={12}><TimelineChart /></Col>
    </Row>
    
    {/* Chart Row 3 */}
    <Row gutter={[16, 16]}>
      <Col span={24}><ModelPerformanceChart /></Col>
    </Row>
    
    {/* Recent Activity Feed */}
    <RecentActivityFeed activities={recentActivity} />
  </PageContainer>
);
```

---

## 🧪 **Testing Checklist**

- [ ] All 8 KPIs display correct values
- [ ] Type Distribution chart shows 4 categories
- [ ] Priority Breakdown shows High (25), Medium (20), Low (5)
- [ ] Validation Status donut shows "28 Pending" in center
- [ ] Timeline chart displays last 30 days
- [ ] Model Performance shows 3 models with metrics
- [ ] Health Score calculates correctly (78/100)
- [ ] Recent Activity shows last 10 events
- [ ] Smart Alerts show 3 alerts with actions
- [ ] Project filter works
- [ ] Release filter works
- [ ] Real-time refresh works
- [ ] Mobile responsive

---

## 📁 **Files to Modify/Create**

### Backend
- `backend/app/services/mongodb_dashboard_service.py` - Add 9 new methods
- `backend/app/routes/dashboard.py` - Add 9 new endpoints

### Frontend
- `frontend/src/services/dashboard.ts` - Add 9 new interfaces + methods
- `frontend/src/pages/dashboard/DashboardPage.tsx` - Complete redesign
- `frontend/src/components/dashboard/` (optional) - Create reusable components:
  - `HealthScoreCard.tsx`
  - `SmartAlerts.tsx`
  - `RecentActivityFeed.tsx`

---

## ⏱️ **Implementation Timeline**

1. **Backend Service Methods** - 2-3 hours
2. **Backend API Routes** - 1 hour
3. **Frontend Service Layer** - 1 hour
4. **Frontend Dashboard Page** - 3-4 hours
5. **Testing & Refinement** - 2 hours

**Total Estimate:** 9-11 hours

---

## 🚀 **Next Steps**

Ready to proceed with full implementation? I'll:
1. Start with backend service methods
2. Add API routes
3. Update frontend service
4. Redesign dashboard page with all components
5. Test end-to-end

**Shall I proceed with the implementation?**
