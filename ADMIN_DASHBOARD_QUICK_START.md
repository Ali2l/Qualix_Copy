# Super Admin Dashboard - Quick Start Guide

## 🚀 **Start the Application**

### Backend
```bash
cd /Users/alialkhowaiter/KiroProjects/Qualix/backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd /Users/alialkhowaiter/KiroProjects/Qualix/frontend
npm start
```

---

## 🎯 **Access the Dashboard**

1. **Login** as super admin user
2. **Navigate to**: `http://localhost:3000/admin/dashboard`
3. **Default View**: Shows ALL tenants aggregated data

---

## 📊 **What You'll See**

### **8 KPI Cards** (Top Row)
- Total Tenants: 2
- Active Projects: 3
- User Stories: 22
- Generated Test Cases: 50
- Test Case Validation Rate: 42%
- AI Generation Jobs: 15
- Project Summaries: 2
- Summary Approval Rate: 50%

### **5 Interactive Charts**

1. **AI Model Usage** (Bar Chart)
   - Shows: Gemma 3 1B (9), Gemma 3 4B (2), Qwen 3 4B (1)

2. **Test Case Validation Status** (Pie Chart)
   - Valid: 42% | Not Validated: 56% | Invalid: 2%

3. **Tenant Activity Comparison** (Grouped Bar)
   - Compares projects, stories, test cases, jobs per tenant

4. **AI Generation Success Rate** (Donut Chart)
   - Completed: 100% | Failed: 0%

5. **Project Summaries Status** (Horizontal Bar)
   - Approved: 1 | Draft: 1

---

## 🔍 **Test Filtering**

### Filter by Tenant
1. Click **Tenant dropdown** → Select "superadmin"
2. Metrics should remain same (only tenant with data)
3. Select "sdaia" → All metrics should show 0

### Filter by Project
1. Click **Project dropdown** → Select specific project
2. Metrics filter to that project only
3. Charts update to show project-specific data

### Reset Filters
- Select "All Projects" in dropdown
- Metrics aggregate back to full view

---

## ✅ **Verify Real-Time Refresh**

1. Open browser **Developer Tools** (F12)
2. Go to **Network** tab
3. Navigate away from dashboard and back
4. You should see automatic API calls to:
   - `/api/v1/admin/dashboard/metrics`
   - `/api/v1/admin/dashboard/charts/*`

---

## 🐛 **Troubleshooting**

### No Data Showing
- **Check**: Backend is running on port 8000
- **Check**: MongoDB connection is active
- **Check**: User has `super_admin` role

### Charts Not Loading
- **Check**: Browser console for JavaScript errors
- **Check**: Network tab for failed API requests
- **Solution**: Refresh the page (Ctrl+R or Cmd+R)

### Filter Not Working
- **Check**: Tenant has data in database
- **Check**: Project belongs to selected tenant
- **Try**: Reset to "All Projects" first

---

## 📱 **Backend API Endpoints**

Test directly with curl:

```bash
# Get all metrics (aggregated from all tenants)
curl http://localhost:8000/api/v1/admin/dashboard/metrics

# Get metrics for specific tenant
curl http://localhost:8000/api/v1/admin/dashboard/metrics?tenant_slug=superadmin

# Get AI model usage
curl http://localhost:8000/api/v1/admin/dashboard/charts/ai-model-usage

# Get tenant activity
curl http://localhost:8000/api/v1/admin/dashboard/charts/tenant-activity

# Get AI success rate
curl http://localhost:8000/api/v1/admin/dashboard/charts/ai-success-rate

# Get project summaries status
curl http://localhost:8000/api/v1/admin/dashboard/charts/project-summaries-status

# Get test case validation
curl http://localhost:8000/api/v1/admin/dashboard/charts/test-case-validation
```

---

## 🎉 **Success Indicators**

✅ Dashboard loads within 2-3 seconds  
✅ All 8 KPI cards show numbers (not zeros)  
✅ All 5 charts render with data  
✅ Filtering updates both KPIs and charts  
✅ Page auto-refreshes when revisited  

---

## 📚 **Next Steps**

1. Test with actual super admin credentials
2. Try filtering by different tenants/projects
3. Verify data accuracy against database
4. Review charts for actionable insights
5. Share feedback on metrics/charts

---

**For detailed documentation, see:** `SUPER_ADMIN_DASHBOARD_ENHANCEMENTS.md`
