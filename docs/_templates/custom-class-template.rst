{{ fullname | escape | underline}}

.. currentmodule:: {{ module }}

{# Exclude inherited members, they are documented in the base class #}
{%- set own_methods = methods | reject("in", inherited_members) | reject("equalto", "__init__") | list %}
{%- set own_attributes = attributes | reject("in", inherited_members) | list %}

.. autoclass:: {{ objname }}
   :members:
   :show-inheritance:

   {% block methods %}
   {% if own_methods %}
   .. rubric:: {{ _('Methods') }}

   .. autosummary::
   {% for item in own_methods %}
      ~{{ name }}.{{ item }}
   {%- endfor %}
   {% endif %}
   {% endblock %}

   {% block attributes %}
   {% if own_attributes %}
   .. rubric:: {{ _('Attributes') }}

   .. autosummary::
   {% for item in own_attributes %}
      ~{{ name }}.{{ item }}
   {%- endfor %}
   {% endif %}
   {% endblock %}
