-- Lookup seed values for Beyond Boundaries.
-- Apply after db/schema.sql:
--   psql "$DATABASE_URL" -f db/seed_lookups.sql
-- Safe to re-run: INSERT ... ON CONFLICT (code) DO NOTHING.

-- categories
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('77fd7480-3c2b-53ae-9e13-6dc252f33983', 'scholarship', 'Scholarship', 10, TRUE, 'Awards that help pay for study.', 'scholarship') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('69f9a7a5-0858-5851-97c4-fc5d36c36658', 'grant', 'Grant', 20, TRUE, 'Need-based or repayable study support listed separately from scholarships.', 'grant') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('697c52c5-d09f-5c28-b997-f510b1968b9b', 'exchange', 'Student exchange', 30, TRUE, 'School or university exchanges abroad.', 'exchange') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('0b7071d3-a201-516d-9d85-f160fe8589dc', 'fellowship', 'Fellowship', 40, TRUE, 'Structured fellowships for study, teaching, or research.', 'fellowship') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('eb6ab316-df5d-56d7-9d10-84b1f92d3a89', 'conference', 'Conference', 50, TRUE, 'Student conferences and summits.', 'conference') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('8eaba7a2-c371-5027-b1d1-911b40f0ae77', 'mun', 'Model UN', 60, TRUE, 'Model United Nations conferences.', 'mun') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('ed98147c-69f3-5e5a-b77f-7277f5c6dce7', 'internship', 'Internship', 70, TRUE, 'Internships and placements.', 'internship') ON CONFLICT (code) DO NOTHING;
INSERT INTO categories (id, code, label, sort_order, is_active, description, icon) VALUES ('a790d72e-1259-5384-a07b-0967fa6c1d32', 'externship', 'Externship', 80, TRUE, 'Observerships and externships, often in medicine.', 'externship') ON CONFLICT (code) DO NOTHING;

-- statuses
INSERT INTO statuses (id, code, label, sort_order, is_active) VALUES ('920605d7-4338-5831-a5e4-f3321691df41', 'draft', 'Draft', 10, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO statuses (id, code, label, sort_order, is_active) VALUES ('cfc3dfd9-3a7b-5085-bb63-5bd584a2f340', 'published', 'Published', 20, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO statuses (id, code, label, sort_order, is_active) VALUES ('25f702ed-99db-5ddb-b693-aa7736f0a646', 'closed', 'Closed', 30, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO statuses (id, code, label, sort_order, is_active) VALUES ('a693c853-d887-5d57-93cd-60caf4f53e27', 'archived', 'Archived', 40, TRUE) ON CONFLICT (code) DO NOTHING;

-- location_modes
INSERT INTO location_modes (id, code, label, sort_order, is_active) VALUES ('32caa311-912f-5e4e-a131-3156e69516a5', 'online', 'Online', 10, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO location_modes (id, code, label, sort_order, is_active) VALUES ('840dbe38-93ce-5e42-9f1d-62eff980f25a', 'in_person', 'In person', 20, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO location_modes (id, code, label, sort_order, is_active) VALUES ('272002bf-e4a4-5ad1-9691-2f8432645191', 'hybrid', 'Hybrid', 30, TRUE) ON CONFLICT (code) DO NOTHING;

-- funding_types
INSERT INTO funding_types (id, code, label, sort_order, is_active) VALUES ('e3eb31e5-e2ce-548c-95d6-c7018865aa2d', 'fully_funded', 'Fully funded', 10, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO funding_types (id, code, label, sort_order, is_active) VALUES ('f4279e16-1e44-511c-aa17-f3b2c7787a92', 'partial', 'Partial funding', 20, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO funding_types (id, code, label, sort_order, is_active) VALUES ('aa45013f-6f4d-5baf-b9fb-c6e38ae172fa', 'stipend', 'Stipend', 30, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO funding_types (id, code, label, sort_order, is_active) VALUES ('022195d9-fc11-522d-9ce9-4b2147952865', 'free', 'Free', 40, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO funding_types (id, code, label, sort_order, is_active) VALUES ('b558b4eb-270c-5299-8871-703f25d1604b', 'paid', 'Paid / self-funded', 50, TRUE) ON CONFLICT (code) DO NOTHING;

-- eligibility_bases
INSERT INTO eligibility_bases (id, code, label, sort_order, is_active) VALUES ('027d0402-2a05-50f5-bd60-6029f8d1b658', 'merit', 'Merit', 10, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO eligibility_bases (id, code, label, sort_order, is_active) VALUES ('9bf811ca-02de-5bff-9b83-011362a29e64', 'need', 'Need', 20, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO eligibility_bases (id, code, label, sort_order, is_active) VALUES ('32f55440-5832-5fba-b71e-c02bf127ef9f', 'merit_and_need', 'Merit and need', 30, TRUE) ON CONFLICT (code) DO NOTHING;
INSERT INTO eligibility_bases (id, code, label, sort_order, is_active) VALUES ('c910bebb-0d14-50a5-878d-a885ebba8dfb', 'open', 'Open', 40, TRUE) ON CONFLICT (code) DO NOTHING;
