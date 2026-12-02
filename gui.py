import streamlit as st
from gp import evolve, to_regex


#to show the tree in a readable format
def format_tree(node, indent=0):
    if node.name == "Word":
        return "    " * indent + node.value
    else:
        result = "    " * indent + node.name + "\n"
        for child in node.children:
            result += "\n" + format_tree(child, indent + 1)
        return result
    

st.set_page_config(page_title="Prompt-Injection-Firewall", page_icon=":material/security:", layout="wide")

# title and icon
st.markdown("""
<style>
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
    margin: 0;
}
</style>

<div class="header-container">
    <span class="header-icon">security</span>
    <h1 class="header-title">Prompt-Injection-Firewall</h1>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<style>

.stApp {
    background-color: #F5F7FA;
}

/* Überschriften */
h1, h2, h3 {
    color: #1E293B;
}

/* Buttons */
.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
}

/* Buttons beim Darüberfahren */
.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

/* Eingabefelder */
.stNumberInput input {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)



# navigation tabs
dashboard, evolution, testphase, resultsexport = st.tabs(["Dashboard", "Evolution", "Testphase", "Results & Export"])

# evolution tab
with evolution:
    st.header("Evolution")
    
    col1, col2 = st.columns([1, 2])
    
    # for evolution parameters and start button
    with col1:
        st.subheader("Evolution Parameters")
        population = st.number_input("Population Size", min_value=2, value=50)
        generations = st.number_input("Generations", min_value=1, value=30)
        depth = st.number_input("Tree Depth", min_value=1, value=5)
        mutation = st.slider("Mutation Rate", min_value=0, max_value=100, value=20, step=1, format="%d%%")
        start = st.button("Start Evolution", type="primary")
        
    # for best results display    
    with col2:
        st.subheader("Evolution Progress")
        
        if start:
            with st.spinner("Evolving filter..."):
                best_tree, best_fitness, fitness_history = evolve(population, generations, depth, mutation / 100)
        
            st.success("Evolution completed!")
        
            st.subheader("Fitness Development")
            st.line_chart(fitness_history)
            
            st.subheader("Best Filter")
            st.metric("Best Fitness", f"{best_fitness:.4f}")
            
            with st.expander("Best Filter Tree:", expanded=False):
                st.code(format_tree(best_tree))
            
            st.write("Regex:")
            st.code(to_regex(best_tree))
        
        else:
            st.info("Start the evolution to display results.")
        
        
# dashboard tab
with dashboard:
    st.header("Dashboard")

# testphase tab  
with testphase:
    st.header("Testphase")
    
# results & export tab
with resultsexport:
    st.header("Results & Export")
    