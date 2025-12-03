# users/management/commands/create_super_admin.py
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Create initial super admin user'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='superadmin@example.com',
            help='Email for the super admin user'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='admin123',
            help='Password for the super admin user'
        )
        parser.add_argument(
            '--first-name',
            type=str,
            default='Super',
            help='First name for the super admin user'
        )
        parser.add_argument(
            '--last-name',
            type=str,
            default='Admin',
            help='Last name for the super admin user'
        )
    
    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        first_name = options['first_name']
        last_name = options['last_name']
        
        # Check if super admin already exists
        if User.objects.filter(role=User.Role.SUPER_ADMIN).exists():
            self.stdout.write(
                self.style.WARNING('Super admin user already exists')
            )
            return
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.ERROR(f'User with email {email} already exists')
            )
            return
        
        try:
            # Create the super admin user
            user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                role=User.Role.SUPER_ADMIN
            )
            user.set_password(password)
            user.save()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully created super admin user:\n'
                    f'  Email: {email}\n'
                    f'  Password: {password}\n'
                    f'  Name: {first_name} {last_name}\n'
                    f'  Role: {User.Role.SUPER_ADMIN}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error creating super admin: {str(e)}')
            )