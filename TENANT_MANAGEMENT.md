# Tenant Management Guide

This guide covers the comprehensive tenant management system in Qualix, including creation, provisioning, and administration of multi-tenant organizations.

## Overview

Qualix uses a database-per-tenant architecture where each tenant organization gets its own dedicated MongoDB database. This provides strong data isolation, security, and scalability for enterprise deployments.

## Tenant Architecture

### Database Structure
- **Master Database** (`qualix`): Stores tenant metadata, logos, and global settings
- **Tenant Databases** (`{slug}_qualix`): Individual databases for each tenant's operational data

### Tenant Metadata
Each tenant has the following properties:
- **Name**: Display name for the organization
- **Slug**: URL-safe identifier (used in subdomains and database names)
- **Status**: Active, inactive, or deletion_pending
- **Logo**: Optional base64-encoded logo with MIME type
- **Database Name**: Automatically generated as `{slug}_qualix`
- **URLs**: Production and local development access URLs

## Creating Tenants

### Via Admin UI (Recommended)

1. **Access Admin Panel**: Log in as a super_admin user
2. **Navigate to Tenants**: Go to Admin → Tenants in the sidebar
3. **Click Create Tenant**: Fill out the tenant creation form
4. **Provide Required Information**:
   - Tenant Name (e.g., "Acme Corporation")
   - Tenant Slug (e.g., "acme" - will be auto-slugified)
   - Initial Admin Email
   - Initial Admin Name (optional)
   - Initial Password (minimum 8 characters)
   - Logo (optional, max 300KB)

5. **Submit**: The system will automatically:
   - Create the tenant database
   - Provision collections and indexes
   - Create the initial admin user in Firebase
   - Set up the user profile in the tenant database
   - Display onboarding URLs

### Via API

```bash
curl -X POST "http://localhost:8000/api/v1/admin/tenants/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_SUPER_ADMIN_JWT_TOKEN" \
  -d '{
    "name": "Demo Company",
    "slug": "demo",
    "initial_admin_email": "admin@demo.com",
    "password": "SecurePassword123!",
    "initial_admin_name": "Demo Admin",
    "logo_base64": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
    "logo_mime_type": "image/png"
  }'
```

## Automatic Provisioning Process

When a tenant is created, the system automatically performs the following steps:

### 1. Database Creation
- Creates a new MongoDB database named `{slug}_qualix`
- Copies the master template structure
- Applies all necessary indexes

### 2. Collection Setup
The following collections are created and populated:
- `users` - User profiles and role assignments
- `projects` - Project information and metadata
- `user_stories` - User story details with project relationships
- `generated_testcases` - AI-generated and manual test cases
- `requests` - Access requests for role assignments
- `sprint_mappings` - Sprint planning and mapping data
- `settings` - Tenant-specific configuration
- `integrations` - Third-party service integrations
- `audit_logs` - Tenant-specific audit trail
- `ai_jobs` - AI processing job queue and status

### 3. User Account Creation
- Creates Firebase Authentication user with the provided email/password
- Sets custom claims with `tenant_admin` role and tenant ID
- Sets `require_password_change: true` flag for security
- Creates user profile in the tenant database

### 4. URL Generation
- Production URL: `https://{slug}.qualix.com`
- Local Development URL: `http://{slug}.qualix.local:3000`

## Tenant Access and Onboarding

### Initial Admin Login
1. **Access Tenant URL**: Use the provided onboarding URL
2. **Login**: Use the initial admin email and password
3. **Change Password**: System will require password change on first login
4. **Complete Setup**: Configure tenant settings and invite additional users

### Subdomain Routing
Tenants are accessed via subdomains:
- Production: `https://acme.qualix.com`
- Local Development: `http://acme.qualix.local:3000`

The system automatically extracts the tenant context from the subdomain and routes requests to the appropriate database.

## Logo Management

### Logo Upload
- **Format**: PNG, JPEG, GIF, WebP
- **Size Limit**: 300KB maximum
- **Storage**: Base64-encoded in tenant metadata
- **Display**: Automatically shown in tenant UI

### Logo Requirements
- Recommended dimensions: 200x200px or smaller
- Square aspect ratio preferred
- High contrast for visibility
- Professional appearance

## Tenant Administration

### Super Admin Capabilities
- Create new tenants
- List all tenants across the platform
- View tenant metadata and statistics
- Access tenant onboarding URLs
- Manage tenant status

### Tenant Admin Capabilities
- Manage users within their tenant
- Configure tenant settings
- Approve user access requests
- Manage projects and test cases
- View tenant-specific analytics

## Security Considerations

### Data Isolation
- Each tenant has a completely separate database
- No cross-tenant data access possible
- Tenant context validated on every request

### Authentication Security
- Initial admin requires password change on first login
- Firebase JWT tokens include tenant context
- Role-based access control enforced at API level

### Logo Security
- File size limits prevent abuse
- MIME type validation
- Base64 encoding prevents script injection

## Monitoring and Maintenance

### Tenant Health Monitoring
- Database connection status
- User activity metrics
- Storage usage tracking
- Performance monitoring

### Backup and Recovery
- Per-tenant database backups
- Logo and metadata backup
- Disaster recovery procedures

## Troubleshooting

### Common Issues

**Tenant Creation Fails**
- Check super_admin JWT token validity
- Verify MongoDB connection
- Ensure slug is unique and valid format
- Check Firebase project configuration

**Subdomain Access Issues**
- Verify DNS configuration for wildcard subdomains
- Check CORS settings for subdomain origins
- Ensure tenant exists and is active

**Logo Upload Problems**
- Verify file size is under 300KB
- Check image format is supported
- Ensure base64 encoding is correct

**Password Change Issues**
- Verify Firebase configuration
- Check custom claims are set correctly
- Ensure user has proper permissions

### Debug Commands

```bash
# List all tenants
curl -X GET "http://localhost:8000/api/v1/admin/tenants/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Check tenant database
mongosh mongodb://localhost:27017/demo_qualix

# Verify Firebase user claims
python scripts/set_user_claims.py get admin@demo.com
```

## Best Practices

### Tenant Naming
- Use descriptive, professional names
- Keep slugs short and memorable
- Avoid special characters in slugs
- Use consistent naming conventions

### Security
- Enforce strong password policies
- Regularly rotate admin passwords
- Monitor user access patterns
- Implement audit logging

### Performance
- Monitor database growth
- Implement data archiving strategies
- Optimize queries for tenant-specific data
- Use appropriate indexes

### Maintenance
- Regular backup verification
- Monitor system resources
- Plan for scaling requirements
- Document tenant-specific configurations

## Migration and Updates

### Tenant Database Updates
- Schema changes applied to all tenant databases
- Migration scripts run per tenant
- Rollback procedures available
- Zero-downtime deployment strategies

### Feature Rollouts
- Gradual feature deployment
- Tenant-specific feature flags
- A/B testing capabilities
- Rollback mechanisms

This tenant management system provides a robust, secure, and scalable foundation for multi-tenant SaaS operations while maintaining strong data isolation and security boundaries.