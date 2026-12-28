/* Exercise the actual C rule functions. Screen I/O is never called. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "riot_rules.h"
volatile uint8_t VBK_REG;
void rr_panel_font(void) { abort(); }
static unsigned tests=0;
#define check(expr) do { ++tests; if(!(expr)){fprintf(stderr, "FAIL line %d  %s\n", __LINE__, #expr); exit(1);} } while(0)

static void start(void) {
    memset(&card, 0x66, sizeof card);
    rules_init();
    check(card.round==1 && card.outcome==LIVE && card.count==0 && card.count_time==0);
    for(int p=0;p<2;p++){
        check(card.falls[p]==0 && card.total[p]==0 && card.points[p]==0);
        check(card.damage[p]==0 && card.damage_all[p]==0);
        for(int n=0;n<ROUND_LIMIT;n++) check(card.score[p][n]==0);
    }
}

static void score(int ap,int rp,int ad,int rd) {
    card.falls[PLAYER]=ap; card.falls[RIVAL]=rp;
    card.total[PLAYER]+=ap; card.total[RIVAL]+=rp;
    card.damage[PLAYER]=ad; card.damage[RIVAL]=rd;
    rules_bell();
}
static void round_scoring(void) {
    check(ROUND_TIME==60 && ROUND_LIMIT==3);
    for(int a=0;a<=2;a++)for(int b=0;b<=2;b++)for(int ad=0;ad<=300;ad+=150)for(int rd=0;rd<=300;rd+=150){
        start();
        score(a,b,ad,rd);
        int p=a>b?9-(a-b):a<b?10:ad<rd?9:10;
        int r=b>a?9-(b-a):b<a?10:rd<ad?9:10;
        check(card.score[PLAYER][0]==p && card.score[RIVAL][0]==r);
        check(card.points[PLAYER]==p && card.points[RIVAL]==r);
        check(card.damage_all[PLAYER]==ad && card.damage_all[RIVAL]==rd);
        check(card.outcome==LIVE);
        rules_new_round();
        check(card.round==2 && card.outcome==LIVE && card.falls[0]+card.falls[1]==0);
        check(card.damage[0]+card.damage[1]==0);
        check(card.points[0]==p && card.points[1]==r && card.score[0][0]==p && card.score[1][0]==r);
        check(card.total[0]==a && card.total[1]==b);
        check(card.damage_all[0]==ad && card.damage_all[1]==rd);
    }
    puts("PASS 81 round score combinations and round resets");
}
static void decision(void) {
    start();
    for(int round=1;round<=3;round++){
        score(0,0,10,10);
        check(card.points[0]==10*round && card.points[1]==10*round);
        if(round!=3) { check(card.outcome==LIVE); rules_new_round(); }
    }
    check(card.outcome==DRAW && card.ahead==2);
    for(int p=0;p<2;p++){
        start();
        /* Equal points, no falls, damage breaks the tie. */
        score(0,0,100-p*50,50+p*50);
        rules_new_round(); score(0,0,30+p*10,40-p*10);
        rules_new_round(); score(0,0,28,28);
        check(card.points[0]==29 && card.points[1]==29);
        check(card.outcome==POINTS && card.ahead==p);

        /* More points wins even when the winner dealt less damage. */
        start();
        score(0,0,16-p,15+p);
        rules_new_round(); score(0,0,19-p,18+p);
        rules_new_round(); score(0,0,p*77,(1-p)*77);
        check(card.points[p]==29 && card.points[p^1]==28);
        check(card.damage_all[p]<card.damage_all[p^1]);
        check(card.outcome==POINTS && card.ahead==p);

        /* A knockdown wins the tiebreak over damage at equal points. */
        start();
        score(p,1-p,128-p*5,123+p*5);
        rules_new_round(); score(0,0,20+p*10,30-p*10);
        rules_new_round(); score(0,0,10+p*15,25-p*15);
        check(card.points[0]==28 && card.points[1]==28);
        check(card.damage_all[p]<card.damage_all[p^1]);
        check(card.outcome==POINTS && card.ahead==p);
    }
    puts("PASS three-round decisions, draw, points > knockdowns > damage");
}
static int advance(int n, int edges) {
    int res=0;
    for(int i=0;i<n;i++) {
        res = rules_count(1,edges);
        if(i<n-1) check(res==0 && card.outcome==LIVE);
    }
    return res;
}
static void tko(void) {
    for(int p=0;p<2;p++) {
        start();
        rules_fall(p,0,0);
        check(card.outcome==LIVE && card.falls[p]==1 && card.total[p]==1);
        check(advance(p?240:120,p?0:J_A)==1 && card.outcome==LIVE);
        rules_fall(p,0,0);
        check(card.outcome==LIVE && card.falls[p]==2 && card.total[p]==2);
        check(advance(p?420:120,p?0:J_A)==1 && card.outcome==LIVE);
        rules_fall(p,0,0);
        check(card.falls[p]==3 && card.total[p]==3 && card.outcome==TKO && card.ahead==(p^1));
        start();
        rules_fall(p,0,0);
        check(advance(p?240:120,p?0:J_A)==1);
        rules_fall(p,0,0);
        check(advance(p?420:120,p?0:J_A)==1);
        rules_bell();rules_new_round();
        rules_fall(p,0,0);
        check(card.total[p]==3 && card.falls[p]==1 && card.outcome==LIVE);
        if(!p)check(card.target==22);
        else check(card.stand_at>10);
    }
    puts("PASS three falls in a round result in TKO either way, falls across rounds do not");
}
static void recovery(void) {
    for(int n=1;n<=5;n++){
        start();
        card.total[0]=n-1;
        rules_fall(PLAYER,5,0);
        int goal=n==1?12:n==2?18:22;
        check(card.target==goal && card.effort==0 && card.count_time==0);
        check(advance(120,0)==0 && card.effort==0 && card.count==2);
        for(int i=1;i<goal;i++)check(rules_count(1,i%2?J_B:J_A)==0 && card.effort==i);
        check(rules_count(1,J_A|J_B)==1 && card.effort==goal && card.outcome==LIVE);
        rules_fall(PLAYER,5,0);
        check(card.count_time==0 && card.count==0 && card.effort==0);
        check(advance(119,J_A|J_B)==0 && card.effort==card.target);
        check(rules_count(1,0)==1 && card.count==2);
    }
    for(int rival=0;rival<8;rival++)for(int n=1;n<=3;n++)for(int gold=0;gold<=1;gold++){
        start();
        card.total[RIVAL]=n-1;
        rules_fall(RIVAL,rival,gold);
        int stop=n==1?4+rival%3:n==2&&!gold?7+rival%3:11;
        check(card.stand_at==stop);
        if(stop<10)check(advance(stop*60,J_A|J_B)==1 && card.count==stop && card.outcome==LIVE);
        else check(advance(600,J_A|J_B)==2 && card.count==10 && card.outcome==KO && card.ahead==PLAYER);
        check(card.effort==0);
    }
    puts("PASS player recovery goals, no held-button credit, two-count minimum, all rival and Rush combinations");
}
static void timeout(void){
    for(int n=0;n<=12;n++) {
        start();
        rules_fall(PLAYER,3,0);
        for(int i=0;i<n;i++)check(rules_count(1,J_A)==0);
        if(n==12) {
            check(advance(120-n,0)==1);continue;
        }
        check(advance(599-n,0)==0 && card.count==9 && card.outcome==LIVE);
        check(rules_count(1,J_A)==2 && card.outcome==KO && card.count==10 && card.ahead==RIVAL);
    }
    start();rules_fall(PLAYER,0,0);
    for(int k=0;k<11;k++)check(rules_count(1,J_A)==0);
    check(advance(587,0)==0);
    check(rules_count(1,J_B)==1 && card.count==9);
    for(int d=1;d<=60;d++){
        start();rules_fall(PLAYER,1,0);
        for(int elapsed=d;elapsed<600;elapsed+=d){
            check(rules_count(d,0)==0 && card.count==elapsed/60);
        }
        check(rules_count(d,0)==2 && card.outcome==KO);
    }
    puts("PASS last possible recovery at 599 ticks and timeout priority at 600, step sizes 1..60");
}
int main(void) {
    round_scoring(); decision(); tko(); recovery(); timeout();
    start();rules_fall(RIVAL,0,0);
    check(rules_count(120,0)==0 && card.count==2);
    check(rules_count(120,0)==1 && card.count==4);
    printf("PASS %u assertions\n",tests);
    return 0;
}
