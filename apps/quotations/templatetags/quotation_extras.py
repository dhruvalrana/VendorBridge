from django import template

register = template.Library()

@register.filter(name='dict_key')
def dict_key(dictionary, key):
    """
    Retrieve value from dictionary based on dynamic key.
    Handles converting keys to str/int if there's a type mismatch.
    """
    if not isinstance(dictionary, dict):
        return None
        
    # Try exact key first
    if key in dictionary:
        return dictionary[key]
        
    # Fallback to string keys
    str_key = str(key)
    if str_key in dictionary:
        return dictionary[str_key]
        
    # Fallback to integer keys
    try:
        int_key = int(key)
        if int_key in dictionary:
            return dictionary[int_key]
    except (ValueError, TypeError):
        pass
        
    return None
