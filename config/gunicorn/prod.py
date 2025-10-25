project_name = "inspeksiya-backend"

wsgi_app = "config.wsgi:application"
loglevel = "debug"
workers = 2
bind = "0.0.0.0:8012"
reload = False
accesslog = errorlog = f"/var/log/gunicorn/{project_name}-prod.log"
capture_output = True
# pidfile = f'/var/run/gunicorn/{project_name}-dev.pid'
# daemon = True
