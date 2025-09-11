text_input = r"""
# Multi-Agent System and Prompt Optimization(Topic 1)
 
Imagine a bustling city where different agents work together to optimize various processes. In this city, we have three key players: **Advisor**, **Evaluator**, and **Prompt Optimizer**. Each of them has their unique role in improving the system's performance.
 
## Detailed Explanation
 
1. **Advisor**:
   - The Advisor processes the current training state using the input processing function $\phi_{\mathrm{adv}}: \left(\mathcal{M}_t, c_t, \mathcal{C}\right) \rightarrow \mathcal{S}_{\mathrm{adv}}$, which transforms training metrics, current configuration, and configuration space into an internal state representation.
   - Then, the decision function $A_{\mathrm{adv}}: \mathcal{S}_{\mathrm{adv}} \rightarrow \Delta c_t$ generates configuration modifications $\Delta c_t$ based on the processed state.
   - This process involves natural language reasoning, where $\mathcal{G}_{\mathrm{adv}}$ is the LM (Language Model) generation function and $\mathrm{prompt_{adv}}$ constructs structured prompts from the agent state.
 
2. **Evaluator**:
   - The Evaluator processes the current training state through the input processing function $\phi_{\mathrm{eval}}: \left(\mathcal{M}_t, c_t, \mathcal{M}_{\mathrm{base}}, c_{\mathrm{base}}\right) \rightarrow \mathcal{S}_{\mathrm{eval}}$.
   - The decision function $A_{\mathrm{eval}}: \mathcal{S}_{\mathrm{eval}} \rightarrow \{0, 1\}$ generates a binary success indicator.
   - Similar to the Advisor, this process involves natural language reasoning, where $\mathcal{G}_{\mathrm{eval}}$ is the LM generation function and $\mathrm{prompt_{eval}}$ constructs structured prompts from the agent state.
 
3. **Prompt Optimizer**:
   - The Prompt Optimizer processes the optimization history through the input processing function $\phi_{\mathrm{opt}}: \left(\mathcal{H}_t, \mathcal{M}_t\right) \rightarrow \mathcal{S}_{\mathrm{opt}}$.
   - The prompt update function $A_{\mathrm{opt}}: \mathcal{S}_{\mathrm{opt}} \rightarrow \Delta \mathrm{prompt}_t$ generates prompt modifications based on the processed state.
   - This process also involves natural language reasoning, where $\mathcal{G}_{\mathrm{opt}}$ is the LM generation function and **promptopt** constructs structured prompts for prompt optimization.
 
## Summary
 
In this multi-agent system, the Advisor, Evaluator, and Prompt Optimizer collaborate to create a self-improving feedback loop. They work together to make the training process adaptive and targeted by referring to both training results and configurations for making appropriate adjustments.
 
Now, can you think of a scenario in your daily life where having multiple agents working together could optimize a process? Share your thoughts!


# This is Topic 2
 
Imagine a bustling city where different agents work together to optimize various processes. In this city, we have three key players: **Advisor**, **Evaluator**, and **Prompt Optimizer**. Each of them has their unique role in improving the system's performance.
 
## Detailed Explanation
 
1. **Advisor**:
   - The Advisor processes the current training state using the input processing function $\phi_{\mathrm{adv}}: \left(\mathcal{M}_t, c_t, \mathcal{C}\right) \rightarrow \mathcal{S}_{\mathrm{adv}}$, which transforms training metrics, current configuration, and configuration space into an internal state representation.
   - Then, the decision function $A_{\mathrm{adv}}: \mathcal{S}_{\mathrm{adv}} \rightarrow \Delta c_t$ generates configuration modifications $\Delta c_t$ based on the processed state.
   - This process involves natural language reasoning, where $\mathcal{G}_{\mathrm{adv}}$ is the LM (Language Model) generation function and $\mathrm{prompt_{adv}}$ constructs structured prompts from the agent state.
 
2. **Evaluator**:
   - The Evaluator processes the current training state through the input processing function $\phi_{\mathrm{eval}}: \left(\mathcal{M}_t, c_t, \mathcal{M}_{\mathrm{base}}, c_{\mathrm{base}}\right) \rightarrow \mathcal{S}_{\mathrm{eval}}$.
   - The decision function $A_{\mathrm{eval}}: \mathcal{S}_{\mathrm{eval}} \rightarrow \{0, 1\}$ generates a binary success indicator.
   - Similar to the Advisor, this process involves natural language reasoning, where $\mathcal{G}_{\mathrm{eval}}$ is the LM generation function and $\mathrm{prompt_{eval}}$ constructs structured prompts from the agent state.
 
3. **Prompt Optimizer**:
   - The Prompt Optimizer processes the optimization history through the input processing function $\phi_{\mathrm{opt}}: \left(\mathcal{H}_t, \mathcal{M}_t\right) \rightarrow \mathcal{S}_{\mathrm{opt}}$.
   - The prompt update function $A_{\mathrm{opt}}: \mathcal{S}_{\mathrm{opt}} \rightarrow \Delta \mathrm{prompt}_t$ generates prompt modifications based on the processed state.
   - This process also involves natural language reasoning, where $\mathcal{G}_{\mathrm{opt}}$ is the LM generation function and **promptopt** constructs structured prompts for prompt optimization.
 
## Summary
 
In this multi-agent system, the Advisor, Evaluator, and Prompt Optimizer collaborate to create a self-improving feedback loop. They work together to make the training process adaptive and targeted by referring to both training results and configurations for making appropriate adjustments.
 
Now, can you think of a scenario in your daily life where having multiple agents working together could optimize a process? Share your thoughts!
"""
