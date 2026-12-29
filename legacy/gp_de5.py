exec(open('gp_de2.py').read().split("h=open")[0])
h=open('de2/held.txt').read()
ctl('de2F5','de2',h,5,.1,8000,3,0);ctl('de2S5','de2',h,5,.1,8000,3,1)
