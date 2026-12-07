import streamlit as st
from gp import evolve, to_regex


# To show the tree in a readable format
def format_tree(node, indent=0):
    if node.name == "Word":
        return "    " * indent + node.value
    else:
        result = "    " * indent + node.name + "\n"
        for child in node.children:
            result += "\n" + format_tree(child, indent + 1)
        return result
    

st.set_page_config(page_title="Prompt-Injection-Firewall", page_icon=":material/security:", layout="wide")

# Visual Adjustments
st.markdown("""
<style>

/* Title and Icon */
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');

.header-container {
    display: flex;
    align-items: center;
    gap: 15px;
}

.header-icon {
    font-family: 'Material Symbols Outlined';
    font-size: 65px;
    color: #333333;
}

.header-title {
    font-size: 35px;
    font-weight: 700;
    font-family: 'Montserrat';
    margin: 0;
}

/* Background */
.stApp{
    background-color: #EDF2F7;
}

/* Start-Button */
.st-key-startbutton button{
    background-color: #8FACC7;
    border-color: #8FACC7;
}

/* Container 1 */
.st-key-cont1{
    background-color: #FFFFFF;
}

/* Container 2 */
.st-key-cont2{
    background-color: #FFFFFF;
}

/* Container 3 */
.st-key-cont3{
    background-color: #FFFFFF;
}

/* Navigation tabs */

/* Tab gap */
[role="tablist"] {
    gap: 40px;
    
}

/* Font size of tabs */
[data-testid="stTab"] p {
    font-size: 20px !important;

}

/* If navigation tab selected, display border */
[data-testid="stTab"][aria-selected="true"] {
    border: 2px solid #B2C5DB;
    border-radius: 10px;
    padding: 10px 20px;
    background-color: #B2C5DB;
    color: #FFFFFF !important;
}

/* Disable standard selection indicator */
.react-aria-SelectionIndicator {
    display: none !important;
}

</style>

<div class="header-container">
    <span class="header-icon">security</span>
    <h1 class="header-title">Prompt-Injection-Firewall</h1>
</div>
""", unsafe_allow_html=True)


# Navigation Tabs
dashboard, evolution, testphase, resultsexport = st.tabs(["📈 Dashboard","🧬 Evolution", "🧪 Testphase", "📝 Results & Export"])

# Evolution Tab
with evolution:
    st.header("Evolution")
    
    col1, col2 = st.columns([1, 2])
    col4, col3 = st.columns([1, 2])
    
    with col1:
        # For evolution parameters & start button
        with st.container(border = True, key="cont1"):
            st.subheader("Evolution Parameters")
            population = st.number_input("Population Size", min_value=2, value=50)
            generations = st.number_input("Generations", min_value=1, value=30)
            depth = st.number_input("Tree Depth", min_value=1, value=5)
            mutation = st.slider("Mutation Rate", min_value=0, max_value=100, value=20, step=1, format="%d%%", key="mutationslider")
            start = st.button("Start Evolution", type="primary", key="startbutton")
        
    # For best results display    
    with col2:
        # Graph: best fitness per generation
        with st.container(border = True, key="cont2"):
            st.subheader("Fitness Development")
            
            if start:
                with st.spinner("Evolving filter..."):
                    best_tree, best_fitness, fitness_history = evolve(population, generations, depth, mutation / 100)
            
                st.success("Evolution completed!")
            
                st.write("Best Fitness per Generation")
                st.line_chart(fitness_history)
                st.caption("    X-axis: Generation  |    Y-axis: Fitness")
                
            else:
                st.info("Start the evolution to display results.")
    
    # Best filter information
    if start:
        with col3:
            with st.container(border = True, key="cont3"):
                st.subheader("Best Filter")
                st.metric("Fitness:", f"{best_fitness:.4f}")
                
                st.divider()
                                
                with st.expander("Filter Tree:", expanded=False, key="tree"):
                    st.code(format_tree(best_tree))
                                    
                st.divider()
                                
                st.write("Regex:")
                st.code(to_regex(best_tree))
                        
        
        
# Dashboard Tab
with dashboard:
    st.header("Dashboard")

# Testphase Tab  
with testphase:
    st.header("Testphase")
    
# Results & Export Tab
with resultsexport:
    st.header("Results & Export")
    