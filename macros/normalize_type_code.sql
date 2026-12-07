{#
  Normalise un code technique (type_code) vers le format TVC-000123.
  Exemples : 'tvc000123' -> 'TVC-000123' ; 'TVC 123' -> 'TVC-000123' ; '' -> null
#}
{% macro normalize_type_code(column) -%}
    case
        when regexp_extract({{ column }}, '(\d+)', 1) <> ''
            then 'TVC-' || lpad(regexp_extract({{ column }}, '(\d+)', 1), 6, '0')
    end
{%- endmacro %}
