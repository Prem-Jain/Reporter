from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from Domain import Category
from Forms import CategoryForm
from Services.CategoryService import CategoryService
import Routes

categoryBlueprint = Blueprint('category', __name__)

@categoryBlueprint.route('/', methods=['GET', 'POST'])
@categoryBlueprint.route('/<int:category_id>', methods=['GET', 'POST'])
@login_required
def manage_categories(category_id=None):
    form = CategoryForm()
    org_id = current_user.org_id
    
    if category_id:  # Editing mode
        category = CategoryService.get_by_id(category_id, org_id)
        if not category:
            flash("Category not found or access denied.", "danger")
            return redirect(url_for('category.manage_categories'))
        if request.method == 'GET':
            form.category_id.data = category.id
            form.categoryName.data = category.categoryName
            form.categoryCode.data = category.categoryCode
    else:
        category = None  # Adding mode

    if form.validate_on_submit():
        if form.category_id.data:  # Edit category
            category_to_edit = CategoryService.get_by_id(form.category_id.data, org_id)
            if category_to_edit:
                category_to_edit.categoryName = form.categoryName.data
                category_to_edit.categoryCode = form.categoryCode.data
                CategoryService.save(category_to_edit)
                flash("Category updated successfully!", "success")
        else:  # Add new category
            new_cat = Category(categoryName=form.categoryName.data, categoryCode=form.categoryCode.data, org_id=org_id)
            CategoryService.save(new_cat)
            flash("Category added successfully!", "success")

        return redirect(url_for('category.manage_categories')) 

    category_list = CategoryService.get_all(org_id)
    return render_template(Routes.CATEGORY, form=form, categorys=category_list, category=category)
    
@categoryBlueprint.route('/delete_category/<int:category_id>', methods=['POST'])
@login_required
def delete_category(category_id):
    if CategoryService.delete(category_id, current_user.org_id):
        flash("Category deleted successfully!", "success")
    else:
        flash("Category not found!", "danger")

    return redirect(url_for('category.manage_categories'))
