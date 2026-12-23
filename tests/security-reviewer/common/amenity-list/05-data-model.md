# Data: Amenities from a list

Both new tables belong to the leasing service.

## Tables
### amenity (new)
One row for each amenity, shared or a company's own. Its name never changes after it was added.

| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key |
| company_id | uuid | Empty for a shared amenity. Otherwise the company that added it. Same type as in the other leasing tables |
| name | text | 1 to 40 characters, trimmed, with single spaces |
| name_key | text | The name in small letters, for comparing. Filled by the leasing service |
| icon | text | One of the 30 icon names, or `general`. Never empty, `general` by default |
| created_at | timestamptz | Never empty |
| created_by | uuid | The platform administrator who added it. Empty for the first 12 and for a company's own, which are in the audit log |
| removed_at | timestamptz | Empty while it can be picked. Set by a removal or a rename |
| removed_by | uuid | The platform administrator who removed or renamed it |

- Unique: `name_key` where `company_id` is empty and `removed_at` is empty.
- Unique: `company_id` and `name_key` where `company_id` is filled and `removed_at` is empty.
- Row-level security, reading: a company sees shared rows and its own. The platform administrator sees only shared rows. The public search sees rows that a live home's property has.
- Row-level security, writing: a company can only add rows of its own. Only the platform administrator can add or change shared rows.
- Rows are never deleted while a property has them.

### property_amenity (new)
One row for each pick.

| Column | Type | Rules |
| --- | --- | --- |
| property_id | uuid | The property. The pick is deleted with it. Same type as the property's own id |
| amenity_id | uuid | The amenity. Has an index for the filter |
| company_id | uuid | The property's company. Never empty |

- Primary key: `property_id` and `amenity_id` together.
- Row-level security, reading: a company sees its own rows. The public search sees rows of properties with a live home.
- Row-level security, writing: only the company's own rows, for a property and an amenity that the company can see.
- The leasing service checks the limit of 30 and that no name is there twice, while it holds a lock on the property.

### property (not changed)
The column with the typed amenities stays as it is. A save from the new form sets it to the same empty value that the app uses today.

## Migration
1. Create `amenity` and `property_amenity` with their indexes and row-level security. The old version doesn't know them and keeps working.
2. Add the 12 shared amenities, each with its icon: Pool, Gym, Parking, Elevator, Laundry room, Air conditioning, Balcony, Garden, Playground, Storage, Security, Pets allowed. The old version doesn't read them.
3. Release the identity service, which then understands the new events. The old leasing service doesn't send them yet, so nothing changes for it.
4. Release the leasing service and the gateway. The old forms still send typed text, and the new version saves it as before. Old and new copies can run together.
5. Release the front end when no old copy of the leasing service runs any more. Old forms that are still open keep working because of step 4.

No typed text is changed or moved in any step.

## Going back
Put the front end back first, then the leasing service. The old version ignores the two new tables, so they can stay. Properties that nobody saved with the new form still show their typed text. Properties that were saved with it show no amenities in the old version: their picks stay in the new tables, and their old typed text is in the audit log.

## Personal data
- Which platform administrator added, renamed or removed a shared amenity. It stays as long as the amenity's row.
- Who added a company's own amenity, or changed a property's picks. It's in the company's audit log, and is kept as long as the other entries there.
- Amenity names are free text, and visitors can see them. The form says not to write names of people there.
