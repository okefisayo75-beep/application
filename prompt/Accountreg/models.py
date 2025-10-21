from django.db import models
from django.core.exceptions import ValidationError

# Create your models here.
class RegisterModel(models.Model):
    
    first_name = models.CharField(max_length=30,help_text="first_nmae")
    last_name = models.CharField(max_length= 30,help_text="last_name")
    phone_number = models.PositiveBigIntegerField()
    email = models.EmailField(unique = True)
    created_at = models.DateTimeField(auto_now_add=True)
    password = models.CharField(max_length = 10)
    Confirm_Password = models.CharField(max_length= 10)

    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Account"
        verbose_name_plural = "Accountregistration"
    
    def __str__(self):
        return f"{self.first_name},{self.last_name}.{self.phone_number},{self.email},{self.password}"
    
    def clean(self):
        if self.email.strip():
         if not any( self.email.lower() and self.email.uppe() ['email', 'gmail.com']):
            raise ValidationError({'email': 'email cannot be empty.'})
         
    def clean(self):
        if self.password != self.Confirm_Password:
          raise ValidationError({'password': 'passwords do not match'})
        

    
        
        
      

    