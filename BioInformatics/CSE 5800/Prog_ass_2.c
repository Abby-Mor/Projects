#include <stdio.h>
#include <string.h>

#define MAXN 1000
#define MOD 73

int score[MAXN + 1][MAXN + 1]; //dp table for score of partial allignments
int count[MAXN + 1][MAXN + 1]; //dp table for count of optimal allignments

int max3(int a, int b, int c) //function to get the max of the three scores
{
    int max = a;

    if (b > max)
        max = b;

    if (c > max)
        max = c;

    return max;
}

int main(void){
    char A[MAXN + 1], B[MAXN + 1]; //arrays to hold the two strings

    scanf("%1000s %1000s", A, B);

    int n = strlen(A); //rows
    int m = strlen(B); //columns

    //base cases
    score[0][0] = 0;
    count[0][0] = 1; //only one way to align two empty strings

    //filling the first column with indels 
    for (int i = 1; i <= n; i++){
        score[i][0] = -i; 
        count[i][0] = 1; //only possible allignment is to have all indels in B
    }
    //filling the first row with indels
    for (int j = 1; j <= m; j++){
        score[0][j] = -j;
        count[0][j] = 1; //only possible allignment is to have all indels in A
    }
    
    for (int i = 1; i <= n; i++){
        for (int j = 1; j <= m; j++){
            int diagnol, up, left; //the last possible scores

            if (A[i - 1] == B[j - 1]){ //if there is a match increase diag score
                diagnol = score[i - 1][j - 1] + 1;
            }
            else{
                diagnol = score[i - 1][j - 1] - 1; //if they dont match then decrease diag score
            }

            up = score[i - 1][j] - 1; //if we add an indel to B decrease the score above
            left = score[i][j - 1] - 1; //if we add an indel to A decrease the score to the left

            score[i][j] = max3(diagnol, up, left); //maximize the scores of the three possible previous to now pick one
            count[i][j] = 0; //initialize the count of the current cell to 0

            if (diagnol == score[i][j]){ //if diag gave max score then[i][j] couunt equal to the count of the diagnol cell
                count[i][j] += count[i - 1][j - 1];
            }
            if (up == score[i][j]){ //if up gave max score then [i][j] couunt equal to the count of the up cell
                count[i][j] += count[i - 1][j];
            }
            if (left == score[i][j]){ //if left gave max score then [i][j] couunt equal to the count of the left cell
                count[i][j] += count[i][j - 1];
            }
            count[i][j] %= MOD; //increase count but use the mod given in the problem to keep it from overflowing

    }
}
    printf("%d\n", count[n][m]);
    return 0;
}
