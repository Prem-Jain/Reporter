from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from Domain import Agent
from Forms import AgentForm
from Services.AgentService import AgentService
import Routes

agentBlueprint = Blueprint('agent', __name__)

@agentBlueprint.route('/', methods=['GET', 'POST'])
@agentBlueprint.route('/<int:agent_id>', methods=['GET', 'POST'])
@login_required
def manage_agents(agent_id=None):
    form = AgentForm()
    org_id = current_user.org_id
    
    if agent_id:  # Editing mode
        agent = AgentService.get_by_id(agent_id, org_id)
        if not agent:
            flash("Agent not found or access denied.", "danger")
            return redirect(url_for('agent.manage_agents'))
        if request.method == 'GET':
            form.agent_id.data = agent.id
            form.agentName.data = agent.agentName
            form.agentNum.data = agent.agentNum
    else:
        agent = None  # Adding mode

    if form.validate_on_submit():
        if form.agent_id.data:  # Edit agent
            agent_to_edit = AgentService.get_by_id(form.agent_id.data, org_id)
            if agent_to_edit:
                agent_to_edit.agentName = form.agentName.data
                agent_to_edit.agentNum = form.agentNum.data
                AgentService.save(agent_to_edit)
                flash("Agent updated successfully!", "success")
        else:  # Add new agent
            new_agent = Agent(agentName=form.agentName.data, agentNum=form.agentNum.data, org_id=org_id)
            AgentService.save(new_agent)
            flash("Agent added successfully!", "success")

        return redirect(url_for('agent.manage_agents')) 

    agents = AgentService.get_all(org_id)
    return render_template(Routes.AGENT, form=form, agents=agents, agent=agent)
    
@agentBlueprint.route('/delete_agent/<int:agent_id>', methods=['POST'])
@login_required
def delete_agent(agent_id):
    if AgentService.delete(agent_id, current_user.org_id):
        flash("Agent deleted successfully!", "success")
    else:
        flash("Agent not found!", "danger")

    return redirect(url_for('agent.manage_agents'))
