from django import forms
from .models import Customer, Order, OrderItem, Product

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'email', 'phone', 'address']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }

class OrderForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.filter(available=True))
    quantity = forms.IntegerField(min_value=1, initial=1)
    
    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        product = self.cleaned_data.get('product')
        
        if product and quantity > product.stock:
            raise forms.ValidationError(f'Only {product.stock} items available in stock.')
        
        return quantity