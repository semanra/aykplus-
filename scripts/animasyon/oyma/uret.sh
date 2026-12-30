u () 
{ 
    python duz.py $1 z_$1.npz > c/z_$1.log 2>&1;
    python irilik2.py B 1 z_$1.npz zb_$1.npz >> c/z_$1.log 2>&1;
    python kivrim.py zb_$1.npz B_$1.npz p_$1 w_s >> c/z_$1.log 2>&1
}
u $1
