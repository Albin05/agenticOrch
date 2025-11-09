import os
from typing import List, Dict, Any, Optional
from mcp.server.fastmcp import FastMCP
from github import Github
from github.GithubException import GithubException

# Create an MCP server
mcp = FastMCP("GitHub MCP Server")

# Initialize GitHub client
def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN environment variable is required")
    return Github(token)

# =============================================================================
# REPOSITORY MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def get_repository_info(owner: str, repo: str) -> Dict[str, Any]:
    """Get basic information about a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        return {
            "name": repository.name,
            "full_name": repository.full_name,
            "description": repository.description,
            "language": repository.language,
            "stars": repository.stargazers_count,
            "forks": repository.forks_count,
            "open_issues": repository.open_issues_count,
            "default_branch": repository.default_branch,
            "created_at": repository.created_at.isoformat(),
            "updated_at": repository.updated_at.isoformat(),
            "url": repository.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def list_repository_issues(owner: str, repo: str, state: str = "open", limit: int = 10) -> List[Dict[str, Any]]:
    """List issues from a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        issues = repository.get_issues(state=state)

        result = []
        for i, issue in enumerate(issues):
            if i >= limit:
                break
            result.append({
                "number": issue.number,
                "title": issue.title,
                "body": issue.body,
                "state": issue.state,
                "author": issue.user.login,
                "created_at": issue.created_at.isoformat(),
                "updated_at": issue.updated_at.isoformat(),
                "url": issue.html_url,
                "labels": [label.name for label in issue.labels]
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_repository_issue(owner: str, repo: str, title: str, body: str = "", labels: Optional[List[str]] = None) -> Dict[str, Any]:
    """Create a new issue in a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        issue = repository.create_issue(
            title=title,
            body=body,
            labels=labels or []
        )

        return {
            "number": issue.number,
            "title": issue.title,
            "body": issue.body,
            "state": issue.state,
            "author": issue.user.login,
            "created_at": issue.created_at.isoformat(),
            "url": issue.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def list_user_repositories(username: str, limit: int = 10) -> List[Dict[str, Any]]:
    """List repositories for a GitHub user"""
    try:
        g = get_github_client()
        user = g.get_user(username)
        repos = user.get_repos()

        result = []
        for i, repo in enumerate(repos):
            if i >= limit:
                break
            result.append({
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description,
                "language": repo.language,
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "private": repo.private,
                "url": repo.html_url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def search_repositories(query: str, sort: str = "stars", order: str = "desc", limit: int = 10) -> List[Dict[str, Any]]:
    """Search for GitHub repositories"""
    try:
        g = get_github_client()
        repos = g.search_repositories(query=query, sort=sort, order=order)

        result = []
        for i, repo in enumerate(repos):
            if i >= limit:
                break
            result.append({
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description,
                "language": repo.language,
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "url": repo.html_url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_repository(name: str, description: str = "", private: bool = False, auto_init: bool = True) -> Dict[str, Any]:
    """Create a new GitHub repository"""
    try:
        g = get_github_client()
        user = g.get_user()

        repo = user.create_repo(
            name=name,
            description=description,
            private=private,
            auto_init=auto_init
        )

        return {
            "name": repo.name,
            "full_name": repo.full_name,
            "description": repo.description,
            "private": repo.private,
            "default_branch": repo.default_branch,
            "clone_url": repo.clone_url,
            "ssh_url": repo.ssh_url,
            "html_url": repo.html_url,
            "created_at": repo.created_at.isoformat()
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def create_file(owner: str, repo: str, file_path: str, content: str, commit_message: str, branch: str = "main") -> Dict[str, Any]:
    """Create a new file in a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Encode content to bytes if it's a string
        content_bytes = content.encode('utf-8') if isinstance(content, str) else content

        result = repository.create_file(
            path=file_path,
            message=commit_message,
            content=content_bytes,
            branch=branch
        )

        return {
            "path": file_path,
            "sha": result["commit"].sha,
            "commit_message": commit_message,
            "branch": branch,
            "html_url": result["content"].html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def update_file(owner: str, repo: str, file_path: str, content: str, commit_message: str, branch: str = "main") -> Dict[str, Any]:
    """Update an existing file in a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get the current file to get its SHA
        file_content = repository.get_contents(file_path, ref=branch)

        # Encode content to bytes if it's a string
        content_bytes = content.encode('utf-8') if isinstance(content, str) else content

        result = repository.update_file(
            path=file_path,
            message=commit_message,
            content=content_bytes,
            sha=file_content.sha,
            branch=branch
        )

        return {
            "path": file_path,
            "sha": result["commit"].sha,
            "commit_message": commit_message,
            "branch": branch,
            "html_url": result["content"].html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def delete_file(owner: str, repo: str, file_path: str, commit_message: str, branch: str = "main") -> Dict[str, Any]:
    """Delete a file from a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get the current file to get its SHA
        file_content = repository.get_contents(file_path, ref=branch)

        result = repository.delete_file(
            path=file_path,
            message=commit_message,
            sha=file_content.sha,
            branch=branch
        )

        return {
            "path": file_path,
            "sha": result["commit"].sha,
            "commit_message": commit_message,
            "branch": branch,
            "deleted": True
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def get_file_content(owner: str, repo: str, file_path: str, branch: str = "main") -> Dict[str, Any]:
    """Get the content of a file from a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        file_content = repository.get_contents(file_path, ref=branch)

        return {
            "path": file_content.path,
            "content": file_content.decoded_content.decode('utf-8'),
            "sha": file_content.sha,
            "size": file_content.size,
            "download_url": file_content.download_url,
            "html_url": file_content.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def create_multiple_files(owner: str, repo: str, files: List[Dict[str, str]], commit_message: str, branch: str = "main") -> Dict[str, Any]:
    """Create multiple files in a GitHub repository in a single commit"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get the latest commit SHA
        ref = repository.get_git_ref(f"heads/{branch}")
        latest_sha = ref.object.sha

        # Get the base tree
        base_tree = repository.get_git_tree(sha=latest_sha)

        # Create tree elements for new files
        tree_elements = []
        for file_info in files:
            content = file_info["content"]
            # Encode content to bytes if it's a string
            content_bytes = content.encode('utf-8') if isinstance(content, str) else content
            blob = repository.create_git_blob(content_bytes.decode('utf-8') if isinstance(content_bytes, bytes) else content_bytes, "utf-8")
            tree_elements.append({
                "path": file_info["path"],
                "mode": "100644",
                "type": "blob",
                "sha": blob.sha
            })

        # Create new tree
        tree = repository.create_git_tree(tree_elements, base_tree)

        # Create commit
        parent = repository.get_git_commit(sha=latest_sha)
        commit = repository.create_git_commit(commit_message, tree, [parent])

        # Update reference
        ref.edit(sha=commit.sha)

        return {
            "commit_sha": commit.sha,
            "commit_message": commit_message,
            "branch": branch,
            "files_created": len(files),
            "files": [f["path"] for f in files]
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def list_repository_contents(owner: str, repo: str, path: str = "", branch: str = "main") -> List[Dict[str, Any]]:
    """List contents of a directory in a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        contents = repository.get_contents(path, ref=branch)
        if not isinstance(contents, list):
            contents = [contents]

        result = []
        for content in contents:
            result.append({
                "name": content.name,
                "path": content.path,
                "type": content.type,
                "size": content.size,
                "sha": content.sha,
                "download_url": content.download_url,
                "html_url": content.html_url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

# =============================================================================
# ISSUE MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def list_all_repository_issues(owner: str, repo: str, state: str = "all", limit: int = 50) -> List[Dict[str, Any]]:
    """List all issues from a GitHub repository (including pull requests)"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        issues = repository.get_issues(state=state)

        result = []
        for i, issue in enumerate(issues):
            if i >= limit:
                break
            result.append({
                "number": issue.number,
                "title": issue.title,
                "body": issue.body,
                "state": issue.state,
                "author": issue.user.login,
                "assignees": [assignee.login for assignee in issue.assignees],
                "labels": [label.name for label in issue.labels],
                "milestone": issue.milestone.title if issue.milestone else None,
                "is_pull_request": issue.pull_request is not None,
                "created_at": issue.created_at.isoformat(),
                "updated_at": issue.updated_at.isoformat(),
                "closed_at": issue.closed_at.isoformat() if issue.closed_at else None,
                "url": issue.html_url,
                "comments": issue.comments
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def update_issue(owner: str, repo: str, issue_number: int, title: Optional[str] = None,
                body: Optional[str] = None, state: Optional[str] = None,
                labels: Optional[List[str]] = None, assignees: Optional[List[str]] = None) -> Dict[str, Any]:
    """Update an existing issue"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        issue = repository.get_issue(issue_number)

        kwargs = {}
        if title is not None:
            kwargs["title"] = title
        if body is not None:
            kwargs["body"] = body
        if state is not None:
            kwargs["state"] = state
        if labels is not None:
            kwargs["labels"] = labels
        if assignees is not None:
            kwargs["assignees"] = assignees

        issue.edit(**kwargs)

        return {
            "number": issue.number,
            "title": issue.title,
            "state": issue.state,
            "updated": True,
            "url": issue.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def add_issue_comment(owner: str, repo: str, issue_number: int, comment: str) -> Dict[str, Any]:
    """Add a comment to an issue"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        issue = repository.get_issue(issue_number)

        comment_obj = issue.create_comment(comment)

        return {
            "issue_number": issue.number,
            "comment_id": comment_obj.id,
            "comment_body": comment_obj.body,
            "author": comment_obj.user.login,
            "created_at": comment_obj.created_at.isoformat(),
            "url": comment_obj.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# =============================================================================
# PULL REQUEST MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def list_pull_requests(owner: str, repo: str, state: str = "open", limit: int = 20) -> List[Dict[str, Any]]:
    """List pull requests from a GitHub repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        pulls = repository.get_pulls(state=state)

        result = []
        for i, pull in enumerate(pulls):
            if i >= limit:
                break
            result.append({
                "number": pull.number,
                "title": pull.title,
                "body": pull.body,
                "state": pull.state,
                "author": pull.user.login,
                "head_branch": pull.head.ref,
                "base_branch": pull.base.ref,
                "head_sha": pull.head.sha,
                "base_sha": pull.base.sha,
                "mergeable": pull.mergeable,
                "merged": pull.merged,
                "draft": pull.draft,
                "assignees": [assignee.login for assignee in pull.assignees],
                "reviewers": [reviewer.login for reviewer in pull.requested_reviewers],
                "labels": [label.name for label in pull.labels],
                "created_at": pull.created_at.isoformat(),
                "updated_at": pull.updated_at.isoformat(),
                "merged_at": pull.merged_at.isoformat() if pull.merged_at else None,
                "url": pull.html_url,
                "comments": pull.comments,
                "review_comments": pull.review_comments,
                "commits": pull.commits,
                "additions": pull.additions,
                "deletions": pull.deletions,
                "changed_files": pull.changed_files
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_pull_request(owner: str, repo: str, title: str, head: str, base: str,
                       body: str = "", draft: bool = False) -> Dict[str, Any]:
    """Create a new pull request"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        pull = repository.create_pull(
            title=title,
            body=body,
            head=head,
            base=base,
            draft=draft
        )

        return {
            "number": pull.number,
            "title": pull.title,
            "body": pull.body,
            "state": pull.state,
            "author": pull.user.login,
            "head_branch": pull.head.ref,
            "base_branch": pull.base.ref,
            "draft": pull.draft,
            "created_at": pull.created_at.isoformat(),
            "url": pull.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def get_pull_request_details(owner: str, repo: str, pull_number: int) -> Dict[str, Any]:
    """Get detailed information about a pull request"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        pull = repository.get_pull(pull_number)

        return {
            "number": pull.number,
            "title": pull.title,
            "body": pull.body,
            "state": pull.state,
            "author": pull.user.login,
            "head_branch": pull.head.ref,
            "base_branch": pull.base.ref,
            "head_sha": pull.head.sha,
            "base_sha": pull.base.sha,
            "mergeable": pull.mergeable,
            "mergeable_state": pull.mergeable_state,
            "merged": pull.merged,
            "merged_by": pull.merged_by.login if pull.merged_by else None,
            "draft": pull.draft,
            "assignees": [assignee.login for assignee in pull.assignees],
            "reviewers": [reviewer.login for reviewer in pull.requested_reviewers],
            "labels": [label.name for label in pull.labels],
            "created_at": pull.created_at.isoformat(),
            "updated_at": pull.updated_at.isoformat(),
            "merged_at": pull.merged_at.isoformat() if pull.merged_at else None,
            "closed_at": pull.closed_at.isoformat() if pull.closed_at else None,
            "url": pull.html_url,
            "comments": pull.comments,
            "review_comments": pull.review_comments,
            "commits": pull.commits,
            "additions": pull.additions,
            "deletions": pull.deletions,
            "changed_files": pull.changed_files
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def merge_pull_request(owner: str, repo: str, pull_number: int, commit_title: str = "",
                      commit_message: str = "", merge_method: str = "merge") -> Dict[str, Any]:
    """Merge a pull request"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        pull = repository.get_pull(pull_number)

        result = pull.merge(
            commit_title=commit_title or f"Merge pull request #{pull_number}",
            commit_message=commit_message,
            merge_method=merge_method
        )

        return {
            "number": pull.number,
            "title": pull.title,
            "merged": result.merged,
            "sha": result.sha,
            "message": result.message,
            "url": pull.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# =============================================================================
# REPOSITORY MANAGEMENT TOOLS (ADVANCED)
# =============================================================================

@mcp.tool()
def delete_repository(owner: str, repo: str) -> Dict[str, Any]:
    """Delete a GitHub repository - USE WITH EXTREME CAUTION"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        repo_name = repository.full_name
        repository.delete()

        return {
            "repository": repo_name,
            "deleted": True,
            "message": f"Repository {repo_name} has been permanently deleted"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def update_repository_settings(owner: str, repo: str, description: Optional[str] = None,
                              homepage: Optional[str] = None, private: Optional[bool] = None,
                              has_issues: Optional[bool] = None, has_wiki: Optional[bool] = None,
                              has_downloads: Optional[bool] = None) -> Dict[str, Any]:
    """Update repository settings"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        kwargs = {}
        if description is not None:
            kwargs["description"] = description
        if homepage is not None:
            kwargs["homepage"] = homepage
        if private is not None:
            kwargs["private"] = private
        if has_issues is not None:
            kwargs["has_issues"] = has_issues
        if has_wiki is not None:
            kwargs["has_wiki"] = has_wiki
        if has_downloads is not None:
            kwargs["has_downloads"] = has_downloads

        repository.edit(**kwargs)

        return {
            "repository": repository.full_name,
            "updated": True,
            "description": repository.description,
            "private": repository.private,
            "has_issues": repository.has_issues,
            "has_wiki": repository.has_wiki,
            "url": repository.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# =============================================================================
# BRANCH MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def list_branches(owner: str, repo: str, limit: int = 20) -> List[Dict[str, Any]]:
    """List all branches in a repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        branches = repository.get_branches()

        result = []
        for i, branch in enumerate(branches):
            if i >= limit:
                break
            result.append({
                "name": branch.name,
                "sha": branch.commit.sha,
                "protected": branch.protected,
                "commit_message": branch.commit.commit.message,
                "commit_author": branch.commit.commit.author.name,
                "commit_date": branch.commit.commit.author.date.isoformat(),
                "commit_url": branch.commit.html_url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_branch(owner: str, repo: str, branch_name: str, source_branch: str = "main") -> Dict[str, Any]:
    """Create a new branch from an existing branch"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get the source branch reference
        source_ref = repository.get_git_ref(f"heads/{source_branch}")
        source_sha = source_ref.object.sha

        # Create new branch
        new_ref = repository.create_git_ref(
            ref=f"refs/heads/{branch_name}",
            sha=source_sha
        )

        return {
            "branch_name": branch_name,
            "source_branch": source_branch,
            "sha": new_ref.object.sha,
            "created": True,
            "ref": new_ref.ref
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def create_branch_with_file(owner: str, repo: str, branch_name: str, file_path: str, 
                           content: str, commit_message: str, source_branch: str = "main") -> Dict[str, Any]:
    """Create a new branch and add a file to it in one operation"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get the source branch reference
        source_ref = repository.get_git_ref(f"heads/{source_branch}")
        source_sha = source_ref.object.sha

        # Get the base tree
        base_commit = repository.get_git_commit(source_sha)
        base_tree = base_commit.tree

        # Create a blob for the new file
        content_bytes = content.encode('utf-8') if isinstance(content, str) else content
        blob = repository.create_git_blob(content_bytes.decode('utf-8') if isinstance(content_bytes, bytes) else content_bytes, "utf-8")

        # Create a new tree with the file
        tree_element = {
            "path": file_path,
            "mode": "100644",
            "type": "blob",
            "sha": blob.sha
        }
        
        new_tree = repository.create_git_tree([tree_element], base_tree)

        # Create a new commit
        new_commit = repository.create_git_commit(
            message=commit_message,
            tree=new_tree,
            parents=[base_commit]
        )

        # Create the new branch pointing to the new commit
        new_ref = repository.create_git_ref(
            ref=f"refs/heads/{branch_name}",
            sha=new_commit.sha
        )

        return {
            "branch_name": branch_name,
            "source_branch": source_branch,
            "file_path": file_path,
            "commit_sha": new_commit.sha,
            "commit_message": commit_message,
            "created": True,
            "ref": new_ref.ref
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def delete_branch(owner: str, repo: str, branch_name: str) -> Dict[str, Any]:
    """Delete a branch from the repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        # Get and delete the branch reference
        ref = repository.get_git_ref(f"heads/{branch_name}")
        ref.delete()

        return {
            "branch_name": branch_name,
            "deleted": True,
            "message": f"Branch '{branch_name}' has been deleted"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def get_branch_info(owner: str, repo: str, branch_name: str) -> Dict[str, Any]:
    """Get detailed information about a specific branch"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        branch = repository.get_branch(branch_name)

        return {
            "name": branch.name,
            "sha": branch.commit.sha,
            "protected": branch.protected,
            "protection_url": branch.protection_url if branch.protected else None,
            "commit": {
                "sha": branch.commit.sha,
                "message": branch.commit.commit.message,
                "author": branch.commit.commit.author.name,
                "author_email": branch.commit.commit.author.email,
                "date": branch.commit.commit.author.date.isoformat(),
                "url": branch.commit.html_url
            }
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def protect_branch(owner: str, repo: str, branch_name: str, enforce_admins: bool = False,
                  required_status_checks: Optional[List[str]] = None,
                  required_pull_request_reviews: bool = True) -> Dict[str, Any]:
    """Enable branch protection rules"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        branch = repository.get_branch(branch_name)

        protection_kwargs = {
            "enforce_admins": enforce_admins
        }

        if required_status_checks:
            protection_kwargs["required_status_checks"] = {
                "strict": True,
                "contexts": required_status_checks
            }

        if required_pull_request_reviews:
            protection_kwargs["required_pull_request_reviews"] = {
                "required_approving_review_count": 1,
                "dismiss_stale_reviews": True
            }

        branch.edit_protection(**protection_kwargs)

        return {
            "branch_name": branch_name,
            "protected": True,
            "enforce_admins": enforce_admins,
            "required_pull_request_reviews": required_pull_request_reviews,
            "message": f"Branch protection enabled for '{branch_name}'"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def unprotect_branch(owner: str, repo: str, branch_name: str) -> Dict[str, Any]:
    """Remove branch protection rules"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        branch = repository.get_branch(branch_name)

        branch.remove_protection()

        return {
            "branch_name": branch_name,
            "protected": False,
            "message": f"Branch protection removed from '{branch_name}'"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# =============================================================================
# LABEL MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def list_labels(owner: str, repo: str) -> List[Dict[str, Any]]:
    """List all labels in a repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        labels = repository.get_labels()

        result = []
        for label in labels:
            result.append({
                "name": label.name,
                "color": label.color,
                "description": label.description,
                "url": label.url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_label(owner: str, repo: str, name: str, color: str, description: str = "") -> Dict[str, Any]:
    """Create a new label in the repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        label = repository.create_label(
            name=name,
            color=color,
            description=description
        )

        return {
            "name": label.name,
            "color": label.color,
            "description": label.description,
            "created": True,
            "url": label.url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def delete_label(owner: str, repo: str, label_name: str) -> Dict[str, Any]:
    """Delete a label from the repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        label = repository.get_label(label_name)

        label.delete()

        return {
            "label_name": label_name,
            "deleted": True,
            "message": f"Label '{label_name}' has been deleted"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def update_label(owner: str, repo: str, label_name: str, new_name: Optional[str] = None,
                color: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
    """Update an existing label"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        label = repository.get_label(label_name)

        kwargs = {}
        if new_name is not None:
            kwargs["name"] = new_name
        if color is not None:
            kwargs["color"] = color
        if description is not None:
            kwargs["description"] = description

        label.edit(**kwargs)

        return {
            "original_name": label_name,
            "name": label.name,
            "color": label.color,
            "description": label.description,
            "updated": True,
            "url": label.url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# =============================================================================
# MILESTONE MANAGEMENT TOOLS
# =============================================================================

@mcp.tool()
def list_milestones(owner: str, repo: str, state: str = "open") -> List[Dict[str, Any]]:
    """List milestones in a repository"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        milestones = repository.get_milestones(state=state)

        result = []
        for milestone in milestones:
            result.append({
                "number": milestone.number,
                "title": milestone.title,
                "description": milestone.description,
                "state": milestone.state,
                "open_issues": milestone.open_issues,
                "closed_issues": milestone.closed_issues,
                "created_at": milestone.created_at.isoformat(),
                "updated_at": milestone.updated_at.isoformat(),
                "due_on": milestone.due_on.isoformat() if milestone.due_on else None,
                "closed_at": milestone.closed_at.isoformat() if milestone.closed_at else None,
                "url": milestone.html_url
            })

        return result
    except GithubException as e:
        return [{"error": f"GitHub API error: {e.data.get('message', str(e))}"}]
    except Exception as e:
        return [{"error": f"Error: {str(e)}"}]

@mcp.tool()
def create_milestone(owner: str, repo: str, title: str, description: str = "",
                    due_date: Optional[str] = None) -> Dict[str, Any]:
    """Create a new milestone"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")

        kwargs = {
            "title": title,
            "description": description
        }

        if due_date:
            from datetime import datetime
            kwargs["due_on"] = datetime.fromisoformat(due_date)

        milestone = repository.create_milestone(**kwargs)

        return {
            "number": milestone.number,
            "title": milestone.title,
            "description": milestone.description,
            "state": milestone.state,
            "created_at": milestone.created_at.isoformat(),
            "due_on": milestone.due_on.isoformat() if milestone.due_on else None,
            "created": True,
            "url": milestone.html_url
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

@mcp.tool()
def delete_milestone(owner: str, repo: str, milestone_number: int) -> Dict[str, Any]:
    """Delete a milestone"""
    try:
        g = get_github_client()
        repository = g.get_repo(f"{owner}/{repo}")
        milestone = repository.get_milestone(milestone_number)

        milestone_title = milestone.title
        milestone.delete()

        return {
            "milestone_number": milestone_number,
            "title": milestone_title,
            "deleted": True,
            "message": f"Milestone '{milestone_title}' has been deleted"
        }
    except GithubException as e:
        return {"error": f"GitHub API error: {e.data.get('message', str(e))}"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

if __name__ == "__main__":
    mcp.run()