import streamlit as st
from adcraft.engine import Brief, CHANNELS, run_campaign, demo_ask, forecast
from adcraft.llm import make_ask
from adcraft.export import bundle

st.set_page_config(page_title='AdCraft AI | Campaign Studio',page_icon='✦',layout='wide')
st.markdown('''<style>.block-container{max-width:1150px;padding-top:2rem;} .eyebrow{letter-spacing:.18em;font-size:.75rem;color:#F4A261;font-weight:700}.hero{padding:24px 28px;border:1px solid #384052;border-radius:18px;background:linear-gradient(115deg,#202337,#30263b);color:#fff;margin-bottom:18px}.hero h1{margin:0;font-size:2.6rem;line-height:1.2}.hero p{color:#d3d8e6;margin:8px 0 0}</style><div class="hero"><div class="eyebrow">PROJECT 002 / CREATIVE INTELLIGENCE</div><h1>AdCraft AI ✦</h1><p>One brief. Multiple channels. A campaign built to be tested.</p></div>''',unsafe_allow_html=True)
with st.sidebar:
    st.header('Studio controls')
    mode=st.radio('Execution mode',['Offline demo','Live AI'])
    key=st.text_input('Groq API key',type='password') if mode=='Live AI' else ''
    model=st.text_input('Model ID','openai/gpt-oss-20b') if mode=='Live AI' else ''
    st.caption('Live mode sends your brief to Groq. Do not enter confidential client data. Keys are not included in campaign exports.')
    st.markdown('**Workflow**\n\nStrategy → Channel creatives → Brand review → Targeted revisions → Human approval')
    st.caption('No automatic publishing, ad spend or verified performance prediction.')
with st.form('brief'):
    st.subheader('01 / Brand brief')
    a,b=st.columns(2)
    brand=a.text_input('Brand name','PosturePulse',max_chars=100)
    audience=b.text_input('Target audience','Gym beginners in India',max_chars=300)
    product=st.text_area('Product or service','A wearable that provides vibration feedback when exercise posture deviates.',max_chars=2000)
    facts=st.text_area('Verified facts / approved claims','Camera-free wearable with motion sensors and vibration feedback. No medical or performance guarantees.',max_chars=2000)
    a,b,c=st.columns(3)
    goal=a.selectbox('Campaign goal',['Awareness','Lead generation','Website visits','Sales'])
    voice=b.selectbox('Brand voice',['Friendly','Professional','Bold','Playful','Premium'])
    days=c.slider('Campaign duration (days)',3,14,7)
    channels=st.multiselect('Channels',CHANNELS,default=['Instagram','Email'])
    budget=st.number_input('Proposed ad budget (INR)',min_value=0,max_value=10000000,value=5000,step=500)
    submitted=st.form_submit_button('✦ Build my campaign',type='primary',use_container_width=True)
if submitted:
    st.session_state.pop('campaign',None)
    if mode=='Live AI' and not key.strip(): st.error('Enter your Groq API key in the sidebar.')
    else:
        try:
            brief=Brief(brand,product,audience,goal,voice,tuple(channels),days,budget,facts)
            status=st.status('Building campaign…',expanded=True)
            result=run_campaign(brief,demo_ask if mode=='Offline demo' else make_ask(key.strip(),model.strip()),lambda step: status.write(step))
            result['mode']=mode
            st.session_state['campaign']=result
            status.update(label='Campaign generated',state='complete',expanded=False)
        except Exception as e:
            if 'status' in locals(): status.update(label='Campaign stopped',state='error')
            st.error(str(e) if isinstance(e,(ValueError,RuntimeError)) else 'Campaign failed. Check configuration and retry.')
r=st.session_state.get('campaign')
if r:
    if r['mode']=='Offline demo': st.warning('OFFLINE DEMO — template-generated sample, not live AI or market research.')
    st.info(r['status']+' • AI review is not a factual or legal guarantee.')
    a,b,c=st.columns(3); a.metric('Channels',len(r['creatives'])); b.metric('Creative variants',2*len(r['creatives'])); c.metric('Budget',f"₹{sum(r['budget'].values()):,.2f}")
    strategy,creative,calendar,lab,review=st.tabs(['Strategy','Creative studio','Campaign calendar','Budget & A/B lab','Review & export'])
    with strategy:
        for k in ('big_idea','positioning','audience_insight','test_hypothesis','metric'):
            st.markdown('**'+k.replace('_',' ').title()+'**'); st.text(r['strategy'][k])
    with creative:
        for ch,d in r['creatives'].items():
            st.subheader(ch); a,b=st.columns(2)
            for col,suffix in [(a,'a'),(b,'b')]:
                with col:
                    with st.container(border=True):
                        st.caption('VARIANT '+suffix.upper()); st.text(d['headline_'+suffix]); st.text_area('Copy',d['copy_'+suffix],key='copy_'+ch+suffix,disabled=True)
            st.write('CTA: '+d['cta']); st.write('Visual direction: '+d['visual_brief'])
    with calendar: st.dataframe(r['calendar'],hide_index=True,use_container_width=True)
    with lab:
        st.caption('Proposed channel split; review suitability before spending. Not connected to advertising platforms.')
        budget_rows=[{'Channel':k,'Budget (INR)':v} for k,v in r['budget'].items()]; st.bar_chart(budget_rows,x='Channel',y='Budget (INR)'); st.dataframe(budget_rows,hide_index=True)
        st.markdown('**Scenario calculator (assumptions only)**')
        a,b=st.columns(2); cpc=a.number_input('Assumed cost per click (INR)',min_value=0.01,value=10.0); rate=b.number_input('Assumed conversion rate (%)',min_value=0.0,max_value=100.0,value=2.0)
        clicks,conversions=forecast(sum(r['budget'].values()),cpc,rate); a.metric('Scenario clicks',f'{clicks:,.0f}'); b.metric('Scenario conversions',f'{conversions:,.1f}')
        st.caption('Not an A/B test result or an actual forecast. Collect real impressions, clicks and conversions before selecting a winner.')
    with review:
        st.write(r['review']['summary']); st.json(r['review']['revise']); st.markdown('**Execution trace**'); st.write(' → '.join(r['trace']))
        st.download_button('Download campaign kit (ZIP)',bundle(r),'adcraft-campaign.zip','application/zip')
