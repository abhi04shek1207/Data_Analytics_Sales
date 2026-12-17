from streamlit.testing.v1 import AppTest
a=AppTest.from_file('streamlit_app.py',default_timeout=30).run()
assert not a.exception
print([m.value for m in a.metric])
assert a.metric[4].value=='13,291,803'
a.selectbox[1].select('Footwear').run()
assert a.metric[1].value=='265'
a.button[0].click().run()
a.slider[0].set_value(100).run()
assert not a.exception and '13,360,100.00' in str([m.value for m in a.markdown])
print('Passed')
