import streamlit as st

st.title('🧮 Calculator')
a = st.number_input('First number', value=0.0, format='%g')
b = st.number_input('Second number', value=0.0, format='%g')
op = st.selectbox('Operation', ['+', '-', '*', '/'])

if st.button('Calculate'):
    if op == '/' and b == 0:
        st.error("Can't divide by zero.")
    else:
        result = {'+': a + b, '-': a - b, '*': a * b, '/': a / b if b else None}[op]
        st.success(f'{a:g} {op} {b:g} = {result:g}')
