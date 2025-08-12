#!/bin/bash
# Script to create non-destructive MongoDB database backups
# Backs up the 'qualix' database and all databases matching '*_qualix'

# Set error handling
set -e

# Create a timestamp for the backup directory
TIMESTAMP=$(date +"%Y%m%d-%H%M")
BACKUP_DIR="./backups/${TIMESTAMP}"

echo "Creating backup directory: ${BACKUP_DIR}"
mkdir -p "${BACKUP_DIR}"

# Function to perform MongoDB backup
backup_database() {
    local db_name=$1
    echo "Backing up database: ${db_name}"
    mongodump --db "${db_name}" --out "${BACKUP_DIR}" --quiet
    if [ $? -eq 0 ]; then
        echo "✅ Successfully backed up ${db_name}"
    else
        echo "❌ Failed to backup ${db_name}"
        exit 1
    fi
}

# Backup the main qualix database
echo "Starting backup process at $(date)"
backup_database "qualix"

# Get a list of all databases matching *_qualix pattern
echo "Finding tenant databases matching '*_qualix' pattern..."
DB_LIST=$(mongo --quiet --eval "db.adminCommand('listDatabases').databases.forEach(function(d) { if(d.name.match(/_qualix$/)) { print(d.name); } })")

# Backup each tenant database
if [ -z "$DB_LIST" ]; then
    echo "No tenant databases found matching '*_qualix' pattern."
else
    echo "Found $(echo "$DB_LIST" | wc -l | xargs) tenant databases to back up"
    
    # Backup each tenant database
    for db in $DB_LIST; do
        backup_database "$db"
    done
fi

echo "All database backups completed successfully at $(date)"
echo "Backup files are located in: ${BACKUP_DIR}"
echo "Total backup size: $(du -sh ${BACKUP_DIR} | cut -f1)"
