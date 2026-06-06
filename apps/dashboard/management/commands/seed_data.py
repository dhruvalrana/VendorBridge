from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.models import UserRole
from apps.vendors.models import Vendor, VendorCategory
from apps.rfq.models import RFQ, RFQItem
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds database with initial users, vendors, and dummy RFQs'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting database seed...')
        
        # 1. Clean existing seed records
        User.objects.filter(username__in=[
            'admin@vendorbridge.com', 
            'officer@vendorbridge.com', 
            'manager@vendorbridge.com', 
            'vendor@vendorbridge.com'
        ]).delete()
        Vendor.objects.filter(company_name__in=['Starlight Industries', 'Delta Corporate Supplies', 'QuickCargo Logi']).delete()
        VendorCategory.objects.filter(name__in=['Raw Materials', 'Office Supplies', 'Logistics Services']).delete()

        # 2. Create Categories
        cat_raw = VendorCategory.objects.create(name='Raw Materials', description='Steel sheets, plastic resins, chemical compounds')
        cat_office = VendorCategory.objects.create(name='Office Supplies', description='Ergonomic furniture, stationery, laptops, IT hardware')
        cat_logi = VendorCategory.objects.create(name='Logistics Services', description='Fulfillment networks, shipping lines, local trucking')
        
        # 3. Create Vendors
        vendor_star = Vendor.objects.create(
            company_name='Starlight Industries',
            category=cat_raw,
            gst_number='29AAAAA1111A1Z1',
            pan_number='AAAAA1111A',
            contact_person='John Doe',
            email='john@starlight.com',
            phone='+1 555-0199',
            designation='Sales Manager',
            address='102 Industrial Area, Sector 4',
            city='Bangalore',
            state='Karnataka',
            pincode='560058',
            bank_name='Silicon Bank',
            account_number='1234567890',
            ifsc_code='SIBL0001234',
            status=Vendor.Status.ACTIVE,
            rating=4.5
        )

        vendor_delta = Vendor.objects.create(
            company_name='Delta Corporate Supplies',
            category=cat_office,
            gst_number='29BBBBB2222B2Z2',
            pan_number='BBBBB2222B',
            contact_person='Jane Smith',
            email='jane@deltasupplies.com',
            phone='+1 555-0188',
            address='Commercial Plaza, Suite 400',
            city='Mumbai',
            state='Maharashtra',
            pincode='400001',
            status=Vendor.Status.ACTIVE,
            rating=4.2
        )

        # 4. Create Users for role-based permission tests
        admin = User.objects.create_superuser(
            username='admin@vendorbridge.com',
            email='admin@vendorbridge.com',
            password='admin123',
            role=UserRole.ADMIN,
            phone='9999999999'
        )

        officer = User.objects.create_user(
            username='officer@vendorbridge.com',
            email='officer@vendorbridge.com',
            password='admin123',
            role=UserRole.PROCUREMENT_OFFICER,
            phone='8888888888'
        )

        manager = User.objects.create_user(
            username='manager@vendorbridge.com',
            email='manager@vendorbridge.com',
            password='admin123',
            role=UserRole.MANAGER,
            phone='7777777777'
        )

        vendor_user = User.objects.create_user(
            username='vendor@vendorbridge.com',
            email='vendor@vendorbridge.com',
            password='admin123',
            role=UserRole.VENDOR,
            vendor_profile=vendor_star,
            phone='6666666666'
        )

        # 5. Create Sample RFQs
        rfq_draft = RFQ.objects.create(
            title='Office Furniture and Supplies Procurement',
            category=cat_office,
            created_by=officer,
            deadline=timezone.now() + timezone.timedelta(days=10),
            status=RFQ.Status.DRAFT,
            notes='Need high-quality ergonomic office chairs, desks, and whiteboard panels.'
        )
        RFQItem.objects.create(rfq=rfq_draft, item_name='Ergonomic Office Chair', specification='Mesh back, adjustable armrest, lumbar support', quantity=15, unit='Nos', order=0)
        RFQItem.objects.create(rfq=rfq_draft, item_name='Adjustable Standing Desk', specification='Electric dual-motor, oak wood finish', quantity=10, unit='Nos', order=1)
        rfq_draft.invited_vendors.add(vendor_delta)

        rfq_open = RFQ.objects.create(
            title='Stainless Steel Sheets for Production',
            category=cat_raw,
            created_by=officer,
            deadline=timezone.now() + timezone.timedelta(days=7),
            status=RFQ.Status.OPEN,
            notes='Grade 304 stainless steel sheets, 2mm thickness, standard cold-rolled specs.'
        )
        RFQItem.objects.create(rfq=rfq_open, item_name='Stainless Steel Sheets 304', specification='Cold-rolled, 2.0mm thickness, 4x8 ft', quantity=100, unit='Sheets', order=0)
        rfq_open.invited_vendors.add(vendor_star)

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
